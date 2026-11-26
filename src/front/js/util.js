// 화면 공통 도우미
export const $ = (id) => document.getElementById(id);

// innerHTML에 넣는 서버 데이터는 반드시 esc()를 거친다
export const esc = (s) => String(s ?? "").replace(/[&<>"']/g,
  (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
