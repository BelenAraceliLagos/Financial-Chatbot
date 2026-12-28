import { create } from "zustand";

export type UserSession = {
  id: number;
  name: string;
  email: string;
};

type SessionState = {
  token: string | null;
  user: UserSession | null;
  startSession: (token: string, user: UserSession) => void;
  endSession: () => void;
};

export const useSessionStore = create<SessionState>((set) => ({
  token: null,
  user: null,
  startSession: (token, user) => set({ token, user }),
  endSession: () => set({ token: null, user: null }),
}));
