const audio = document.getElementById('background-audio');
const audioStatus = document.getElementById('audio-status');
const snowLayer = document.getElementById('snow-layer');

const createSnow = () => {
  if (!snowLayer) {
    return;
  }

  const flakeCount = window.innerWidth < 640 ? 22 : 34;
  snowLayer.replaceChildren();

  for (let index = 0; index < flakeCount; index += 1) {
    const flake = document.createElement('span');
    const size = 2 + Math.random() * 5;

    flake.className = 'snowflake';
    flake.style.left = `${Math.random() * 100}%`;
    flake.style.width = `${size}px`;
    flake.style.height = `${size}px`;
    flake.style.opacity = `${0.28 + Math.random() * 0.45}`;
    flake.style.animationDuration = `${8 + Math.random() * 10}s`;
    flake.style.animationDelay = `${Math.random() * -16}s`;
    flake.style.setProperty('--drift', `${-36 + Math.random() * 72}px`);
    snowLayer.appendChild(flake);
  }
};

const playAudio = async () => {
  if (!audio) {
    return;
  }

  try {
    audio.volume = 1;
    await audio.play();
    audioStatus.textContent = 'Âm thanh đang tự động phát';
  } catch (error) {
    audioStatus.textContent = 'Trình duyệt đang chặn autoplay, âm thanh sẽ thử phát lại khi có tương tác';
  }
};

if (audio) {
  audio.addEventListener('canplaythrough', playAudio, { once: true });
  audio.addEventListener('playing', () => {
    audioStatus.textContent = 'Âm thanh đang tự động phát';
  });
}

window.addEventListener('load', playAudio);
window.addEventListener('load', createSnow);
window.addEventListener('resize', createSnow);

document.addEventListener('visibilitychange', () => {
  if (!document.hidden) {
    playAudio();
  }
});

const retryEvents = ['touchstart', 'pointerdown', 'click'];
for (const eventName of retryEvents) {
  document.addEventListener(
    eventName,
    () => {
      playAudio();
    },
    { once: true, passive: true },
  );
}
