import { createContext, useContext } from 'react'

export const AuthContext = createContext(null)

/** U komponenti: const { user, login, logout } = useAuth() */
export function useAuth() {
  return useContext(AuthContext)
}
