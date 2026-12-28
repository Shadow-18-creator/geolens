import { create } from 'zustand'

interface AppState {
  activeWatchlistId: string | null
  setActiveWatchlistId: (id: string | null) => void
  chatOpen: boolean
  setChatOpen: (open: boolean) => void
  selectedCitation: string | null
  setSelectedCitation: (key: string | null) => void
  sidebarCollapsed: boolean
  setSidebarCollapsed: (collapsed: boolean) => void
  disclaimerDismissed: boolean
  setDisclaimerDismissed: (dismissed: boolean) => void
}

export const useAppStore = create<AppState>((set) => ({
  activeWatchlistId: '00000000-0000-0000-0000-000000000002',
  setActiveWatchlistId: (id) => set({ activeWatchlistId: id }),
  chatOpen: false,
  setChatOpen: (open) => set({ chatOpen: open }),
  selectedCitation: null,
  setSelectedCitation: (key) => set({ selectedCitation: key }),
  sidebarCollapsed: false,
  setSidebarCollapsed: (collapsed) => set({ sidebarCollapsed: collapsed }),
  disclaimerDismissed: false,
  setDisclaimerDismissed: (dismissed) => set({ disclaimerDismissed: dismissed }),
}))
