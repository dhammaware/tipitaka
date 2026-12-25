// Kiểm tra (d): đối chiếu chuyển chữ của ta với thư viện @pnfo/pali-converter của chính tipitaka.lk.
// Dùng: node tools/bjt_crosscheck.mjs <đường dẫn index.js của thư viện> <vào.json> <ra.json>
// vào.json: danh sách chuỗi Sinhala; ra.json: danh sách chuỗi La-tinh do thư viện chuyển.
import { readFileSync, writeFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
const [lib, inp, out] = process.argv.slice(2);
const { convert, Script } = await import(pathToFileURL(lib).href);
const strings = JSON.parse(readFileSync(inp, 'utf8'));
writeFileSync(out, JSON.stringify(strings.map(s => convert(s, Script.LATN, Script.SINH))));
