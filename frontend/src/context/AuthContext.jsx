import {
  createContext,
  useContext,
  useEffect,
  useState,
} from "react";

import api from "../api/api";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  /*
   * Check whether the current authentication
   * token/session is still valid.
   */
  useEffect(() => {
    const checkAuth = async () => {
      try {
        const response = await api.get("/auth/me");

        console.log("AUTH USER:", response.data);

        setUser(response.data);
      } catch (error) {
        console.log("No authenticated user.");

        setUser(null);
      } finally {
        /*
         * VERY IMPORTANT
         *
         * ProtectedRoute waits for this.
         */
        setLoading(false);
      }
    };

    checkAuth();
  }, []);

  /*
   * Logout
   */
  const logout = () => {
    /*
     * Remove whatever authentication data
     * your axios interceptor/token system uses.
     */

    localStorage.removeItem("token");
    localStorage.removeItem("access_token");

    setUser(null);
  };

  /*
   * Login helper.
   *
   * Your Login page can continue using
   * its existing login implementation.
   */
  const login = (userData) => {
    setUser(userData);
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        login,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}