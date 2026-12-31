import { useSyncExternalStore } from "react";
import { createInitialSession, reduceSession, type SessionEvent } from "./reducer";
import type { SessionState } from "./types";

type Listener = () => void;

export class SimulationStore {
  private state: SessionState;
  private readonly listeners = new Set<Listener>();

  constructor(seed = 1) {
    this.state = createInitialSession(seed);
  }

  getState = (): SessionState => this.state;

  dispatch = (event: SessionEvent): void => {
    this.state = reduceSession(this.state, event);
    this.listeners.forEach((listener) => listener());
  };

  reset = (seed = this.state.clock.seed): void => {
    this.state = createInitialSession(seed);
    this.listeners.forEach((listener) => listener());
  };

  subscribe = (listener: Listener): (() => void) => {
    this.listeners.add(listener);
    return () => this.listeners.delete(listener);
  };
}

export const simulationStore = new SimulationStore(7559819);

export function useSimulationState(): SessionState {
  return useSyncExternalStore(simulationStore.subscribe, simulationStore.getState, simulationStore.getState);
}

export function dispatch(
  eventOrType: SessionEvent | SessionEvent["type"],
  payload: Record<string, unknown> = {},
): void {
  simulationStore.dispatch(
    typeof eventOrType === "string" ? { type: eventOrType, payload } : eventOrType,
  );
}
