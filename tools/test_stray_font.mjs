// Kiểm phông nhỏ dùng cho dấu Sinhala lạc giữa chữ La-tinh: mọi dấu lạc trong dữ liệu Pāli và trên trang /pali/ phải có nét trong phông
// và nằm trong unicode-range của pali.css; thiếu một trong hai thì người đọc thấy ô vuông, hoặc trình duyệt tải cả phông Sinhala lớn.
import assert from 'node:assert';
import { readdirSync, readFileSync } from 'node:fs';
import { brotliDecompressSync } from 'node:zlib';

const root = new URL('../', import.meta.url), at = p => new URL(p, root), read = p => readFileSync(at(p), 'utf8');
const hex = c => 'U+' + c.toString(16).toUpperCase().padStart(4, '0');

/** Các mã chữ có nét trong một tệp WOFF2: đọc bảng cmap dạng 4 và 12 (WOFF2 không biến đổi bảng này). */
function codepoints(file) {
  const b = readFileSync(at(file)), count = b.readUInt16BE(12), known = 63, out = new Set();
  assert.equal(b.toString('latin1', 0, 4), 'wOF2', file);
  let p = 48, offset = 0, cmap;
  const base128 = () => { let v = 0, x; do { x = b[p++]; v = v * 128 + (x & 127); } while (x & 128); return v; };
  for (let i = 0; i < count; i++) {
    const flags = b[p++], tag = flags & known, custom = tag === known ? b.toString('latin1', p, (p += 4)) : '';
    let size = base128();
    const version = flags >> 6, glyf = tag === 10 || tag === 11;      // glyf, loca: có biến đổi khi version là 0; bảng khác thì ngược lại
    if (glyf ? version !== 3 : version !== 0) size = base128();
    if (tag === 0 || custom === 'cmap') cmap = offset;
    offset += size;
  }
  const d = brotliDecompressSync(b.subarray(p, p + b.readUInt32BE(20))), u16 = q => d.readUInt16BE(q), u32 = q => d.readUInt32BE(q);
  for (let i = 0; i < u16(cmap + 2); i++) {
    const t = cmap + u32(cmap + 4 + i * 8 + 4);
    if (u16(t) === 12) {
      for (let g = 0; g < u32(t + 12); g++) for (let c = u32(t + 16 + g * 12); c <= u32(t + 20 + g * 12); c++) out.add(c);
    } else if (u16(t) === 4) {
      const n = u16(t + 6);
      for (let q = 0; q < n; q += 2) {
        const end = u16(t + 14 + q), start = u16(t + 16 + n + q), delta = u16(t + 16 + 2 * n + q), ro = t + 16 + 3 * n + q, range = u16(ro);
        for (let c = start; c <= end && c !== 0xffff; c++) {
          const g = range ? u16(ro + range + 2 * (c - start)) : c;
          if (range ? g : (g + delta) & 0xffff) out.add(c);
        }
      }
    }
  }
  return out;
}

const css = read('site/assets/pali.css');
const face = css.match(/@font-face\{font-family:"TK Sinhala Sign";[^}]*url\((fonts\/[\w-]+\.woff2)\)[^}]*unicode-range:([^};]+)\}/);
assert(face, 'pali.css thiếu phông của dấu lạc');
const glyphs = codepoints('site/assets/' + face[1]), range = new Set(face[2].split(',').map(x => parseInt(x.trim().slice(2), 16)));
assert.deepEqual([...glyphs].sort(), [...range].sort(), 'nét trong phông khác unicode-range của pali.css');
assert(codepoints('site/assets/fonts/NotoSerifSinhala-400.woff2').size > 80, 'bộ đọc phông phải đọc được phông đầy đủ');

// ba dấu đã gặp trong nguồn (U+0DD9 ở Trung Bộ, U+0DD4 ở Tương Ưng Bộ, U+0DCF ở Tiểu Bộ), và mọi dấu có trong kho
const seen = new Map([[0x0dd9, 'Trung Bộ'], [0x0dd4, 'Tương Ưng Bộ, sn-3 trang 10'], [0x0dcf, 'Tiểu Bộ, kn-ps-1-1-17 trang 148']]);
const note = (text, where) => { for (const c of text.match(/[\u0d80-\u0dff]/g) || []) if (!seen.has(c.charCodeAt(0))) seen.set(c.charCodeAt(0), where); };
let files = 0;
// tên tệp: <bộ>-<số>… (dn-1, sn-3-1) và <bộ>-<sách>-<số>… hay <bộ>-<sách> của Tiểu Bộ (kn-ps-1-1-17, kn-petk); không lấy MANIFEST.json
for (const name of readdirSync(at('data/pali/bjt')).filter(n => /^[a-z]+(-[a-z]+)?(-\d+)*\.json$/.test(n))) {
  files++;
  for (const page of JSON.parse(read('data/pali/bjt/' + name)).pages) for (const e of [...page.entries, ...page.footnotes]) note(e.text, `${name} trang ${page.pageNum}`);
}
assert(files >= 120, 'không đọc được dữ liệu BJT, kể cả các tệp của Tiểu Bộ');
let pages = 0;
for (const name of readdirSync(at('site/pali/bjt/sutta'))) for (const [, sign] of read('site/pali/bjt/sutta/' + name).matchAll(/<span class="stray" lang="pi-Sinh">([^<]*)<\/span>/g)) { pages++; note(sign, name); }
assert(pages >= 3, 'không thấy dấu lạc nào trên trang, có thể khuôn đã đổi');
for (const [c, where] of seen) assert(glyphs.has(c) && range.has(c), `dấu ${hex(c)} (${where}) chưa có trong ${face[1]}`);
console.log(`ĐẠT: ${seen.size} dấu Sinhala lạc (${[...seen.keys()].map(hex).join(', ')}) đều có trong phông nhỏ`);
