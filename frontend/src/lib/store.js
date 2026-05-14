/**
 * Auth state store using localStorage.
 * Simple reactive store without external deps.
 */

function createStore(initialState) {
  let state = { ...initialState }
  const listeners = new Set()

  function getState() { return state }
  function setState(partial) {
    state = { ...state, ...(typeof partial === 'function' ? partial(state) : partial) }
    listeners.forEach((l) => l(state))
  }
  function subscribe(listener) {
    listeners.add(listener)
    return () => listeners.delete(listener)
  }
  return { getState, setState, subscribe }
}

const authStore = createStore({
  token: localStorage.getItem('access_token') || null,
  user: JSON.parse(localStorage.getItem('user') || 'null'),
})

export function useAuthStore() {
  const [, forceUpdate] = window.__reactUseReducer?.((n) => n + 1, 0) || [null, () => {}]
  return {
    ...authStore.getState(),
    login: (token, refreshToken, user) => {
      localStorage.setItem('access_token', token)
      localStorage.setItem('refresh_token', refreshToken)
      localStorage.setItem('user', JSON.stringify(user))
      authStore.setState({ token, user })
      forceUpdate?.()
    },
    logout: () => {
      localStorage.removeItem('access_token')
      localStorage.removeItem('refresh_token')
      localStorage.removeItem('user')
      authStore.setState({ token: null, user: null })
      window.location.href = '/login'
    },
    setUser: (user) => {
      localStorage.setItem('user', JSON.stringify(user))
      authStore.setState({ user })
    },
  }
}
