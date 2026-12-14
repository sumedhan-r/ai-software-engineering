import { useState, type FormEvent } from "react";

import styles from "./GreetingForm.module.css";
import { useGreeting, type GreetingRequest } from "./useGreeting";

export function GreetingForm() {
  // What is in the inputs: changes on every keystroke.
  const [name, setName] = useState("");
  const [language, setLanguage] = useState("en");
  // What was last submitted: changes only on submit, and is what gets fetched.
  const [submitted, setSubmitted] = useState<GreetingRequest | null>(null);

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); // stop the browser's full-page form submit
    setSubmitted({ name: name.trim(), language: language.trim() });
  }

  return (
    <section className={styles.card}>
      <form className={styles.form} onSubmit={handleSubmit}>
        <label>
          Name
          <input value={name} onChange={(e) => setName(e.target.value)} required />
        </label>
        <label>
          Language
          <input value={language} onChange={(e) => setLanguage(e.target.value)} required />
        </label>
        <button type="submit" disabled={!name.trim()}>
          Greet
        </button>
      </form>
      <GreetingResult request={submitted} />
    </section>
  );
}

function GreetingResult({ request }: { request: GreetingRequest | null }) {
  const { data, error, isFetching } = useGreeting(request);

  if (isFetching) return <p aria-live="polite">Loading…</p>;
  if (error)
    return (
      <p role="alert" className={styles.error}>
        {error.message}
      </p>
    );
  if (data) return <p className={styles.message}>{data.message}</p>;
  return null;
}
