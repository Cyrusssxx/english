/* 备份含「词句练习收藏」回归：jsdom 载入 storage.js，桩掉 IndexedDB 读写，
   验证 backupExport 带上 expressions_fav，backupImport 合并而非覆盖。 */
const fs = require('fs');
const path = require('path');
const { JSDOM } = require('E:/deps_cache/jsdom-test/node_modules/jsdom');

const PWA = path.join(__dirname, '..', 'pwa');
const storageJs = fs.readFileSync(path.join(PWA, 'js/storage.js'), 'utf8');
const dom = new JSDOM('<!DOCTYPE html><body><input type="file" id="f"></body>', {
    runScripts: 'outside-only', url: 'http://localhost/index.html', pretendToBeVisual: true,
});
const win = dom.window;
const d = win.document;
let ok = true;
const fail = m => { ok = false; console.log('FAIL ' + m); };
const pass = m => console.log('OK   ' + m);
const wait = ms => new Promise(r => setTimeout(r, ms));

win.navigator.serviceWorker = { register: () => Promise.resolve(), addEventListener: () => {} };
win.toast = () => {};
try { win.eval(storageJs); } catch (e) { fail('storage.js 执行异常: ' + e.message); }

// 桩：dbAll 返回空；openDB 用假事务立刻 oncomplete（jsdom 无 IndexedDB）
win.dbAll = () => Promise.resolve([]);
win.openDB = () => Promise.resolve({
    transaction: () => ({
        objectStore: () => ({ clear() {}, put() {} }),
        set oncomplete(fn) { setTimeout(fn, 0); },
        set onerror(fn) {},
    }),
});
win.getDecks = () => [{ id: 'default', name: '我的生词本' }];
win.getActiveDeck = () => 'default';
// 桩：导出走 URL.createObjectURL 捕获 blob 文本
let exported = null;
win.URL.createObjectURL = blob => { exported = blob; return 'blob:fake'; };
win.URL.revokeObjectURL = () => {};
let downloaded = false;
win.HTMLAnchorElement.prototype.click = function () { downloaded = true; };

(async () => {
    // 1. 导出含 expressions_fav
    const favs = ['alpha|阿尔法', 'beta|贝塔'];
    win.localStorage.setItem('ex_fav_v1', JSON.stringify(favs));
    await win.backupExport();
    if (!downloaded || !exported) { fail('导出未触发'); }
    else {
        const text = await exported.text();
        const payload = JSON.parse(text);
        if (!Array.isArray(payload.expressions_fav) || payload.expressions_fav.length !== 2
            || payload.expressions_fav[0] !== 'alpha|阿尔法') fail('导出缺/错 expressions_fav: ' + JSON.stringify(payload.expressions_fav));
        else pass('导出备份含 expressions_fav 2 条');
        global.__payload = text;
    }

    // 2. 导入合并：本机已有 1 条，备份带 2 条（其中 1 条重复）→ 合成 2 条
    win.localStorage.setItem('ex_fav_v1', JSON.stringify(['beta|贝塔', 'local|本机']));
    const payload2 = JSON.stringify({ version: 1, vocab: [], expressions_fav: ['alpha|阿尔法', 'beta|贝塔'] });
    win.FileReader = class {
        readAsText() { this.result = payload2; if (this.onload) this.onload(); }
    };
    const input = d.getElementById('f');
    Object.defineProperty(input, 'files', { value: [{}], configurable: true });
    await win.backupImport(input);
    await wait(1200); // 等导入后的 reload 定时器
    const merged = JSON.parse(win.localStorage.getItem('ex_fav_v1') || '[]');
    if (merged.length !== 3 || !merged.includes('alpha|阿尔法') || !merged.includes('local|本机')) {
        fail('导入未合并去重: ' + JSON.stringify(merged));
    } else pass('导入合并去重：本机 2 + 备份 2 → 3 条');

    // 3. 旧备份无该字段：不清空本机
    win.localStorage.setItem('ex_fav_v1', JSON.stringify(['keep|保留']));
    const old = JSON.stringify({ version: 1, vocab: [] });
    win.FileReader = class {
        readAsText() { this.result = old; if (this.onload) this.onload(); }
    };
    Object.defineProperty(input, 'files', { value: [{}], configurable: true });
    await win.backupImport(input);
    const kept = JSON.parse(win.localStorage.getItem('ex_fav_v1') || '[]');
    if (kept.length !== 1 || kept[0] !== 'keep|保留') fail('旧备份导入清空了收藏: ' + JSON.stringify(kept));
    else pass('旧备份无字段：本机收藏不丢');

    // 4. 单独的收藏 JSON（纯数组）从备份入口导入：只合并，不动其它数据，不 reload
    win.localStorage.setItem('ex_fav_v1', JSON.stringify(['base|基础']));
    win.FileReader = class {
        readAsText() { this.result = JSON.stringify(['solo|单独', 'base|基础']); if (this.onload) this.onload(); }
    };
    Object.defineProperty(input, 'files', { value: [{}], configurable: true });
    await win.backupImport(input);
    const solo = JSON.parse(win.localStorage.getItem('ex_fav_v1') || '[]');
    if (solo.length !== 2 || !solo.includes('solo|单独')) fail('单独收藏 JSON 导入失败: ' + JSON.stringify(solo));
    else pass('单独收藏 JSON 从备份入口导入：合并去重');

    console.log(ok ? '\nBACKUP FAV ALL PASS' : '\nBACKUP FAV HAS FAILURES');
    process.exit(ok ? 0 : 1);
})();
