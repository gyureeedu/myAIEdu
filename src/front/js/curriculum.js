// 8주 커리큘럼 아코디언
import { getCurriculum } from "./api.js";
import { $, esc } from "./util.js";

export async function loadCurriculum() {
  try {
    const { lessons } = await getCurriculum();
    $("weeks").innerHTML = lessons.map((l) => `
      <div class="week">
        <button type="button" aria-expanded="false">
          <span class="num">${l.week_no}주</span>
          <span><span class="stage">${esc(l.stage)}</span><span class="wtitle">${esc(l.title)}</span></span>
          <span class="chev">▼</span>
        </button>
        <div class="detail">
          <h4>내 업무 실습</h4><p>${esc(l.practice)}</p>
          <div class="safety"><strong>오늘의 5분 안전 교육</strong><br>${esc(l.safety_topic)}</div>
        </div>
      </div>`).join("");
    document.querySelectorAll(".week > button").forEach((b) =>
      b.addEventListener("click", () => {
        const w = b.parentElement;
        w.classList.toggle("open");
        b.setAttribute("aria-expanded", w.classList.contains("open"));
      }));
  } catch (e) { $("weeks").innerHTML = `<p class="sub">${esc(e.message)}</p>`; }
}
