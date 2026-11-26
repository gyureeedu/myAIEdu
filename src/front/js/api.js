// 백엔드 API 호출. 서버의 {"error": "..."} 메시지를 그대로 Error로 던진다.
async function request(path, options) {
  const res = await fetch(path, options);
  let data = null;
  try { data = await res.json(); } catch (e) {}
  if (!res.ok) throw new Error((data && data.error) || "요청에 실패했습니다. 잠시 후 다시 시도해 주세요.");
  return data;
}

const postJson = (path, body) => request(path, {
  method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
});

export const getCurriculum = () => request("/api/curriculum");
export const getCohorts = () => request("/api/cohorts");
export const apply = (body) => postJson("/api/apply", body);

// FastAPI가 코드에서 자동으로 만드는 OpenAPI 명세. API 실습 화면이 이것을 읽는다.
export const getOpenApi = () => request("/openapi.json");

// 실습 화면용 호출. 오류 응답도 throw하지 않고 상태 코드와 본문을 그대로 돌려준다.
// 결과(상태, 응답 시간, 본문)를 화면에 보여 주기 위해서다.
export async function callApi(method, path, body) {
  const started = performance.now();
  const init = { method };
  if (body !== undefined) {
    init.headers = { "Content-Type": "application/json" };
    init.body = JSON.stringify(body);
  }
  const res = await fetch(path, init);
  let data = null;
  try { data = await res.json(); } catch (e) {}
  return { ok: res.ok, status: res.status, data, ms: Math.round(performance.now() - started) };
}

// 읽기 전용(GET) 실습 호출. 경로 변수는 URL 인코딩해서 채운다.
export const runGet = (template, pathParams) => {
  const path = template.replace(/\{(\w+)\}/g, (_, k) => encodeURIComponent(pathParams[k] ?? ""));
  return callApi("GET", path);
};

// ---- 실습 테스트 전용 호출 -------------------------------------------------
// 주의: labCreateStudent는 검증(422)에서 막히는 잘못된 입력만 보낸다.
// 검증을 통과하면 실제 수강생이 생기므로, 통과할 입력을 여기서 보내지 않는다.
export const labCurriculum = () => callApi("GET", "/api/curriculum");
export const labLesson = (week) => callApi("GET", `/api/curriculum/${encodeURIComponent(week)}`);
export const labCohorts = () => callApi("GET", "/api/cohorts");
export const labStudent = (id) => callApi("GET", `/api/students/${encodeURIComponent(id)}`);
export const labCreateStudent = (body) => callApi("POST", "/api/students", body);
