// A small hand-written state machine. Each state owns its enter and exit;
// both may return a promise (a GSAP timeline is thenable), and the machine
// waits for them so the camera never jumps mid-move.

export type StateId = "loading" | "intro" | "choose" | "monitor" | "phone" | "about" | "contact";

export interface State {
  enter?(from: StateId | null): void | Promise<unknown>;
  exit?(to: StateId): void | Promise<unknown>;
}

/** Which state each state backs out to. */
export const PARENT: Partial<Record<StateId, StateId>> = {
  monitor: "choose",
  phone: "choose",
  about: "choose",
  contact: "choose",
};

export class Machine {
  current: StateId | null = null;
  private busy = false;
  private pending: StateId | null = null;
  private readonly listeners = new Set<(to: StateId, from: StateId | null) => void>();

  constructor(private readonly states: Record<StateId, State>) {}

  get isBusy() {
    return this.busy;
  }

  onChange(fn: (to: StateId, from: StateId | null) => void) {
    this.listeners.add(fn);
  }

  /** Go to a state. Requests made during a transition are queued (latest wins). */
  async go(to: StateId): Promise<void> {
    if (to === this.current && !this.busy) return;
    if (this.busy) {
      this.pending = to;
      return;
    }
    this.busy = true;
    const from = this.current;
    try {
      if (from) await this.states[from].exit?.(to);
      this.current = to;
      for (const fn of this.listeners) fn(to, from);
      await this.states[to].enter?.(from);
    } finally {
      this.busy = false;
    }
    const next = this.pending;
    this.pending = null;
    if (next && next !== this.current) await this.go(next);
  }
}
