import { useState } from "react";
import { login, setToken } from "./api";

export default function Login({ onLogin }) {
  const [username, setUsername] = useState("");

  async function submit(e) {
    e.preventDefault();
    const res = await login({
      twitter_username: username,
      twitter_token: "abc",
      twitter_secret: "xyz",
    });
    setToken(res.access_token);
    onLogin(res.access_token);
  }

  return (
    <form onSubmit={submit}>
      <h2>Login</h2>
      <input
        placeholder="Twitter username"
        value={username}
        onChange={(e) => setUsername(e.target.value)}
      />
      <button>Login</button>
    </form>
  );
}
