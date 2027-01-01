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

class VolumeControl {
  constructor() {
    this.volume = 50; // 0-100
    this.interval = null;
  }

  setVolume(value) {
    this.volume = Math.max(0, Math.min(100, value));
    this.updateUI();
  }

  increase(amount) {
    this.setVolume(this.volume + amount);
  }

  decrease(amount) {
    this.setVolume(this.volume - amount);
  }

  getCurrentVolume() {
    return this.volume;
  }

  updateUI() {
    document.getElementById('volume-display').textContent = `${this.volume}%`;
  }
}

class GearControl {
  constructor() {
    this.gear = 'P'; // P, R, N, D, 1-6
  }

  setGear(gear) {
    const validGears = ['P', 'R', 'N', 'D', '1', '2', '3', '4', '5', '6'];
    if (validGears.includes(gear)) {
      this.gear = gear;
      this.updateUI();
    }
  }

  getCurrentGear() {
    return this.gear;
  }

  updateUI() {
    document.getElementById('gear-display').textContent = this.gear;
  }
}

// Initialize controls
const clock = new SystemClock();
const volume = new VolumeControl();
const gear = new GearControl();

// Start clock updates
clock.start();

// Example UI update functions (would be connected to actual UI elements)
function updateClockDisplay() {
  document.getElementById('clock-display').textContent = clock.getCurrentTime();
}

function updateVolumeDisplay() {
  document.getElementById('volume-display').textContent = `${volume.getCurrentVolume()}%`;
}

function updateGearDisplay() {
  document.getElementById('gear-display').textContent = gear.getCurrentGear();
}

// Initialize UI
updateClockDisplay();
updateVolumeDisplay();
updateGearDisplay();
