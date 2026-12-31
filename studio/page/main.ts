import { mount } from "../src/app/app.ts";
const app = document.getElementById("app")!, was = (globalThis as any).claude?.hot?.data ?? {};
const places = ["look", "tongue", "pulse", "needle", "tuina", "dispense"], at = (): any => location.hash.slice(1);
const m = mount(app, { assets: "assets/", caseId: was.caseId });
if (places.includes(at())) void m.go(at());
addEventListener("hashchange", () => { if (places.includes(at())) void m.go(at()); });
