import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../state/AuthContext";
import { AuthFrame, Field } from "./Login";

export function Signup() {
  const navigate = useNavigate();
  const { signup } = useAuth();
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  async function handleSubmit(event: React.FormEvent) {
    event.preventDefault();
    setError("");
    try {
      await signup({ name, email, password });
      navigate("/profile");
    } catch {
      setError("Could not create account. Try another email and use a 6+ character password.");
    }
  }

  return (
    <AuthFrame title="Create your CreditPath account" subtitle="Use demo details only. This MVP stores credentials locally for testing.">
      <form className="space-y-4" onSubmit={handleSubmit}>
        <Field label="Name" value={name} onChange={setName} />
        <Field label="Email" value={email} onChange={setEmail} type="email" />
        <Field label="Password" value={password} onChange={setPassword} type="password" />
        {error ? <div className="rounded-md bg-red-50 p-3 text-sm text-red-700">{error}</div> : null}
        <button className="btn-primary w-full" type="submit">Create account</button>
      </form>
      <p className="mt-5 text-center text-sm text-muted">
        Already have an account? <Link className="font-semibold text-brand-700" to="/login">Login</Link>
      </p>
    </AuthFrame>
  );
}
