class LifecycleStateMachine {
  constructor() {
    this.state = 'cold'; // cold, ignition, booting, ready, running
    this.stateHandlers = {
      cold: this.coldState.bind(this),
      ignition: this.ignitionState.bind(this),
      booting: this.bootingState.bind(this),
      ready: this.readyState.bind(this),
      running: this.runningState.bind(this)
    };
    this.transitionTo('cold');
  }

  transitionTo(newState) {
    if (this.stateHandlers[newState]) {
      this.stateHandlers[newState]();
      this.state = newState;
      this.updateUI();
    }
  }

  coldState() {
    console.log('Transitioning to Cold state');
    document.getElementById('status-indicator').textContent = 'Cold';
  }

  ignitionState() {
    console.log('Transitioning to Ignition state');
    document.getElementById('status-indicator').textContent = 'Ignition';
  }

  bootingState() {
    console.log('Transitioning to Booting state');
    document.getElementById('status-indicator').textContent = 'Booting';
  }

  readyState() {
    console.log('Transitioning to Ready state');
    document.getElementById('status-indicator').textContent = 'Ready';
  }

  runningState() {
    console.log('Transitioning to Running state');
    document.getElementById('status-indicator').textContent = 'Running';
  }

  updateUI() {
    // Update any additional UI elements based on current state
    switch (this.state) {
      case 'cold':
        // Cold state UI
        break;
      case 'ignition':
        // Ignition state UI
        break;
      case 'booting':
        // Booting state UI
        break;
      case 'ready':
        // Ready state UI
        break;
      case 'running':
        // Running state UI
        break;
    }
  }
}

// Initialize state machine
const stateMachine = new LifecycleStateMachine();

// Example state transitions (would be triggered by actual events)
function startIgnition() {
  stateMachine.transitionTo('ignition');
}

function startBooting() {
  stateMachine.transitionTo('booting');
}

function setReady() {
  stateMachine.transitionTo('ready');
}

function startRunning() {
  stateMachine.transitionTo('running');
}

// Initialize UI
stateMachine.updateUI();
