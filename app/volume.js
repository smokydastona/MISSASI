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

// Initialize volume control
const volume = new VolumeControl();

// Initialize volume display
volume.updateUI();
