document.addEventListener("DOMContentLoaded", async () => {
  const video = document.getElementById("face-video");
  const canvas = document.getElementById("face-canvas");
  const button = document.getElementById("start-scan");
  const message = document.getElementById("scan-message");
  if (!video || !button) return;

  try {
    await startVideo(video);
    video.classList.add("no-mirror");
    video.style.transform = "none";
  } catch (error) {
    message.textContent = "Camera access is required for facial login.";
    message.classList.add("error");
  }

  button.addEventListener("click", async () => {
    message.className = "scan-message";
    if (!video.videoWidth) {
      message.textContent = "Camera is not ready yet.";
      message.classList.add("error");
      return;
    }
    button.disabled = true;
    message.textContent = "Scanning biometric profile...";
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    const context = canvas.getContext("2d");
    context.setTransform(1, 0, 0, 1, 0, 0);
    context.drawImage(video, 0, 0);

    const data = new FormData();
    data.append("image", canvas.toDataURL("image/jpeg", 0.92));

    try {
      const response = await fetch(button.dataset.scanUrl, {
        method: "POST",
        headers: {
          "X-CSRFToken": csrfToken(),
          "X-Requested-With": "XMLHttpRequest"
        },
        credentials: "same-origin",
        body: data
      });

      const contentType = response.headers.get("content-type") || "";
      const payload = contentType.includes("application/json")
        ? await response.json()
        : { ok: false, message: await response.text() };

      if (response.ok && payload.ok) {
        message.textContent = "Identity confirmed. Opening secure portal...";
        message.classList.add("success");
        window.location.href = payload.redirect;
        return;
      }

      const fallbackMessage = response.status === 403
        ? "Recognition request was blocked by server security. Refresh the page and try again."
        : response.status >= 500
          ? "Recognition service failed on the server. Check the Django console."
          : "Face recognition failed.";

      message.textContent = payload.message || fallbackMessage;
      message.classList.add("error");
      button.disabled = false;
    } catch (error) {
      message.textContent = "Unable to contact recognition service. Check the browser network tab and Django console.";
      message.classList.add("error");
      button.disabled = false;
    }
  });
});

