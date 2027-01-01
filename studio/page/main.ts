import { mount } from "../src/app/app.ts";
const app = document.getElementById("app")!, hot = (globalThis as any).claude?.hot, places = ["hall", "look", "tongue", "pulse", "needle", "tuina", "dispense"];
function start(was: any): void {
  const m = mount(app, { assets: "assets/", caseId: was?.caseId, review: was?.review, lang: was?.lang }), show = (): void => { const p = location.hash.slice(1); if (places.includes(p)) void m.go(p as any); };
  show(); addEventListener("hashchange", show); hot?.snapshot?.(() => m.state());
}
if (hot?.ready) hot.ready(start); else start(hot?.data);
