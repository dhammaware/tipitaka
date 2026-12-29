// Nạp chỉ mục tìm theo ý nghĩa lên Vectorize; chạy trong CI (.github/workflows/meaning-index.yml).
// Cần biến môi trường CLOUDFLARE_ACCOUNT_ID và CLOUDFLARE_API_TOKEN (quyền Workers AI, Vectorize). Không in khoá.
import { readFileSync } from 'node:fs';
import { MODEL, INDEX_NAME, CORPUS_PATH, TOPICS_PATH, MAJJHIMA_FILE, VINAYA_PATH, VINAYA_QUESTIONS_PATH, buildCorpus } from '../worker/corpus.js';

const BATCH = 100, TEXT_BATCH = 50, TRIES = 4, WAIT_STEP = 10000, WAIT_LIMIT = 600000;

// Trung bình các vector đoạn rồi đưa về độ dài 1.
function average(vectors) {
  if (vectors.length === 1) return vectors[0];
  const sum = vectors[0].map((_, i) => vectors.reduce((a, v) => a + v[i], 0));
  const length = Math.hypot(...sum) || 1;
  return sum.map(x => x / length);
}

export async function loadIndex({ account, token, fetch = globalThis.fetch, wait = WAIT_STEP }) {
  const site = new URL('../site', import.meta.url).pathname;
  const majjhima = readFileSync(new URL('../' + MAJJHIMA_FILE, import.meta.url), 'utf8');
  const { items, hash } = await buildCorpus(readFileSync(site + CORPUS_PATH, 'utf8'), readFileSync(site + TOPICS_PATH, 'utf8'), majjhima,
    readFileSync(site + VINAYA_PATH, 'utf8'), readFileSync(site + VINAYA_QUESTIONS_PATH, 'utf8'));
  const call = async (path, type, body) => {
    let r;
    // dịch vụ quá thời gian chờ hay quá tải thì đợi rồi gọi lại; upsert cùng mã nên gọi lại không sinh trùng
    for (let attempt = 1; ; attempt++) {
      r = await fetch('https://api.cloudflare.com/client/v4/accounts/' + account + path,
        { method: 'POST', headers: { authorization: 'Bearer ' + token, 'content-type': type }, body });
      if (attempt >= TRIES || !(r.status === 408 || r.status === 429 || r.status >= 500)) break;
      await new Promise(ok => setTimeout(ok, wait * attempt));
    }
    const data = await r.json().catch(() => ({}));
    if (!r.ok || !data.success) throw new Error('Cloudflare trả lỗi ' + r.status + ' ở ' + path + ': ' + JSON.stringify(data.errors || []));
    return data.result;
  };
  const index = '/vectorize/v2/indexes/' + INDEX_NAME;
  // Dấu mã băm nằm ở vector cuối, nạp sau cùng: thấy nó đúng mã thì cả lượt đã vào.
  const loaded = async () => {
    const [marker] = await call(index + '/get_by_ids', 'application/json', JSON.stringify({ ids: [items[items.length - 1].id] }));
    return !!(marker && marker.metadata && marker.metadata.hash === hash);
  };
  if (await loaded()) return { skipped: true, count: items.length };
  for (let i = 0; i < items.length; i += BATCH) {
    const part = items.slice(i, i + BATCH);
    const texts = part.flatMap(x => x.chunks || [x.text]), vectors = [];
    for (let j = 0; j < texts.length; j += TEXT_BATCH) {
      const { data } = await call('/ai/run/' + MODEL, 'application/json', JSON.stringify({ text: texts.slice(j, j + TEXT_BATCH) }));
      vectors.push(...data);
    }
    let next = 0;
    const values = part.map(x => average(vectors.slice(next, next += x.chunks ? x.chunks.length : 1)));
    await call(index + '/upsert', 'application/x-ndjson',
      part.map((x, j) => JSON.stringify({ id: x.id, namespace: x.namespace, values: values[j], metadata: { hash } })).join('\n'));
  }
  for (let waited = 0; !await loaded(); waited += wait) {
    if (waited >= WAIT_LIMIT) throw new Error('Nạp xong nhưng quá 10 phút Vectorize chưa thấy dữ liệu');
    await new Promise(ok => setTimeout(ok, wait));
  }
  return { skipped: false, count: items.length };
}

if (process.argv[1] === new URL(import.meta.url).pathname) {
  const account = process.env.CLOUDFLARE_ACCOUNT_ID, token = process.env.CLOUDFLARE_API_TOKEN;
  if (!account || !token) {
    console.error('Chưa đặt CLOUDFLARE_ACCOUNT_ID hoặc CLOUDFLARE_API_TOKEN trong GitHub Secrets.');
    process.exit(1);
  }
  const done = await loadIndex({ account, token });
  console.log(done.skipped ? 'Chỉ mục đã đúng, không nạp lại.' : 'Đã nạp ' + done.count + ' mục.');
}
