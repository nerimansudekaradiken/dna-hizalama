// Sunucuya yapılan istekler. Hatalar kullanıcıya gösterilecek mesajla fırlatılır.

const UNREACHABLE = "Sunucuya ulaşılamadı. Bağlantınızı kontrol edip yeniden deneyin.";
const UNEXPECTED = "Sunucu beklenmeyen bir yanıt verdi. Biraz sonra yeniden deneyin.";

async function request(path, options) {
  let response;
  try {
    response = await fetch(path, options);
  } catch {
    throw new Error(UNREACHABLE);
  }
  const body = await response.json().catch(() => null);
  if (!response.ok) {
    throw new Error(typeof body?.detail === "string" ? body.detail : UNEXPECTED);
  }
  if (body === null) throw new Error(UNEXPECTED);
  return body;
}

function post(path, data) {
  return request(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
}

export const analyze = (sequence) => post("/api/analyze", { sequence });
export const align = (input) => post("/api/align", input);
export const getHistory = () => request("/api/history");
