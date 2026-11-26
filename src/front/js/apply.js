// 기수 선택과 수강 신청 폼
import { apply, getCohorts } from "./api.js";
import { $, esc } from "./util.js";

let selectedCohort = null;

export async function loadCohorts() {
  try {
    const list = await getCohorts();
    if (!list.length) { $("cohorts").innerHTML = '<p class="sub">현재 모집 중인 기수가 없습니다.</p>'; return; }
    $("cohorts").innerHTML = list.map((c) => {
      const full = c.remaining === 0;
      return `<label class="cohort${full ? " full" : ""}">
        <input type="radio" name="cohort" value="${c.id}" ${full ? "disabled" : ""}>
        <span><strong>${esc(c.name)}</strong><br>시작일 ${esc(c.start_date)}</span>
        <span class="meta">${full ? "마감" : `<span class="left">남은 자리 ${c.remaining}석</span><br>정원 ${c.capacity}명`}</span>
      </label>`;
    }).join("");
    document.querySelectorAll('input[name="cohort"]').forEach((r) =>
      r.addEventListener("change", () => {
        selectedCohort = Number(r.value);
        document.querySelectorAll(".cohort").forEach((el) =>
          el.classList.toggle("sel", el.contains(r) && r.checked));
      }));
  } catch (e) { $("cohorts").innerHTML = `<p class="sub">${esc(e.message)}</p>`; }
}

function showError(text) { const m = $("msg"); m.className = "msg err"; m.textContent = text; }

const radio = (n) => (document.querySelector(`input[name="${n}"]:checked`) || {}).value || null;

async function onSubmit(ev) {
  ev.preventDefault();
  $("msg").className = "msg";
  const name = $("name").value.trim(), phone = $("phone").value.trim();
  if (!selectedCohort) return showError("기수를 먼저 선택해 주세요.");
  if (!name) return showError("이름을 입력해 주세요.");
  if (!phone) return showError("연락처를 입력해 주세요.");
  const btn = $("submit"); btn.disabled = true; btn.textContent = "신청 중...";
  try {
    const r = await apply({
      name, phone, cohort_id: selectedCohort,
      age_group: radio("age_group"), persona: radio("persona"),
      industry: $("industry").value.trim() || null,
    });
    $("doneTitle").textContent = `${r.student_name}님, 신청이 완료되었습니다!`;
    $("doneBody").textContent = `${r.cohort_name} (시작일 ${r.start_date}) 수강이 접수되었습니다. 입력하신 연락처로 안내드릴게요.`;
    $("applyBox").style.display = "none"; $("done").style.display = "block";
  } catch (e) {
    showError(e.message);
    loadCohorts();
  } finally { btn.disabled = false; btn.textContent = "수강 신청 완료하기"; }
}

function onAgain() {
  $("form").reset(); selectedCohort = null;
  $("done").style.display = "none"; $("applyBox").style.display = "block";
  loadCohorts();
}

export function initApplyForm() {
  $("form").addEventListener("submit", onSubmit);
  $("again").addEventListener("click", onAgain);
}
