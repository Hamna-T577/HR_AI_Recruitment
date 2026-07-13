import {
  createContext,
  useContext,
  useEffect,
  useState,
} from "react";

import {
  login as loginApi,
  getCurrentUser,
} from "../api/auth";

const AuthContext = createContext();

export function AuthProvider({ children }) {

  const [user, setUser] = useState(null);

  const [loading, setLoading] = useState(true);

  const token = localStorage.getItem("hr_token");

  useEffect(() => {

    async function loadUser() {

      if (!token) {

        setLoading(false);

        return;
      }

      try {

        const me = await getCurrentUser();

        setUser(me);

      } catch {

        logout();

      }

      setLoading(false);

    }

    loadUser();

  }, []);

  async function login(email, password) {

    const result = await loginApi(
      email,
      password
    );

    localStorage.setItem(
      "hr_token",
      result.access_token
    );

    const me = await getCurrentUser();

    localStorage.setItem(
      "hr_user",
      JSON.stringify(me)
    );

    setUser(me);

    return me;
  }

  function logout() {

    localStorage.removeItem("hr_token");

    localStorage.removeItem("hr_user");

    setUser(null);
  }

  return (

    <AuthContext.Provider
      value={{
        user,
        loading,
        login,
        logout,
        isAuthenticated: !!user,
      }}
    >

      {children}

    </AuthContext.Provider>

  );
}

export function useAuth() {

  return useContext(AuthContext);

}