// src/utils/stream.ts
export async function streamSSEPost(url: string, formData: FormData, onEvent: (data: any) => void) {
  const res = await fetch(url, {
    method: "POST",
    body: formData,
  });

  if (!res.ok) {
    const txt = await res.text();
    throw new Error(`Server error ${res.status}: ${txt}`);
  }

  const reader = res.body!.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });

    // parse lines like SSE "data: {...}\n\n"
    let idx;
    while ((idx = buffer.indexOf("\n\n")) !== -1) {
      const rawEvent = buffer.slice(0, idx).trim();
      buffer = buffer.slice(idx + 2);
      // event may have multiple lines; combine them
      const lines = rawEvent.split("\n").map(l => l.replace(/^data:\s?/, ""));
      const payload = lines.join("\n");
      try {
        const parsed = JSON.parse(payload);
        onEvent(parsed);
      } catch (err) {
        // ignore parse errors
        console.warn("Failed parse SSE payload:", payload, err);
      }
    }
  }

  // flush any trailing payload
  if (buffer.trim()) {
    const payload = buffer.replace(/^data:\s?/, "");
    try {
      onEvent(JSON.parse(payload));
    } catch {}
  }
}

