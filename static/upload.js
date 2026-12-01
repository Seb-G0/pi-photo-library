const input = document.getElementById("upload-input");
const bar = document.getElementById("upload-bar");
const spinner = bar.querySelector(".spinner");
const status = document.getElementById("upload-status");
const progress = document.getElementById("upload-progress");
const done = document.getElementById("upload-done");
const chunkBytes = Number(input.dataset.chunkBytes);
const csrfToken = document.querySelector('meta[name="csrf-token"]').content;
let uploading = false;

async function post(url, body, contentType = "application/octet-stream") {
  let error;
  for (let attempt = 0; attempt < 3; attempt++) {
    try {
      const response = await fetch(url, { method: "POST", body, headers: { "X-CSRFToken": csrfToken, "Content-Type": contentType } });
      if (response.ok) return response.json();
      error = new Error(await response.text());
      if (response.status < 500) break;
    } catch (failure) {
      error = failure;
    }
  }
  throw error;
}

async function uploadFile(file, onChunk) {
  const { id } = await post("/upload/start", JSON.stringify({ filename: file.name, size: file.size }), "application/json");
  for (let offset = 0; offset < file.size; offset += chunkBytes) {
    const chunk = file.slice(offset, offset + chunkBytes);
    await post(`/upload/${id}/chunk?offset=${offset}`, chunk);
    onChunk(offset + chunk.size);
  }
  await post(`/upload/${id}/finish`);
}

function showRunning(running) {
  uploading = running;
  spinner.hidden = !running;
  done.hidden = running;
}

input.addEventListener("change", async () => {
  const files = [...input.files];
  const total = files.reduce((sum, file) => sum + file.size, 0);
  let finishedBytes = 0;
  let failed = 0;
  bar.hidden = false;
  showRunning(true);
  for (const [index, file] of files.entries()) {
    status.textContent = `Uploading ${index + 1} of ${files.length}`;
    try {
      await uploadFile(file, sent => (progress.value = (finishedBytes + sent) / total));
    } catch {
      failed++;
    }
    finishedBytes += file.size;
    progress.value = finishedBytes / total;
  }
  status.textContent = failed ? `${files.length - failed} uploaded, ${failed} failed` : `${files.length} uploaded`;
  showRunning(false);
  input.value = "";
});

done.addEventListener("click", () => location.reload());
addEventListener("beforeunload", event => uploading && event.preventDefault());
