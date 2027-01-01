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

// Initialize gear control
const gear = new GearControl();

// Initialize gear display
gear.updateUI();
