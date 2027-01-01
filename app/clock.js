class SystemClock {
  constructor() {
    this.time = new Date();
    this.interval = null;
  }

  update() {
    this.time = new Date();
    this.updateUI();
  }

  start() {
    if (this.interval) return;
    this.update();
    this.interval = setInterval(() => this.update(), 1000);
  }

  stop() {
    if (this.interval) {
      clearInterval(this.interval);
      this.interval = null;
    }
  }

  getCurrentTime() {
    return this.time.toLocaleTimeString();
  }
}

// Initialize clock
const clock = new SystemClock();
clock.start();

// Update clock display
function updateClockDisplay() {
  document.getElementById('clock-display').textContent = clock.getCurrentTime();
}

// Start clock updates immediately
updateClockDisplay();
