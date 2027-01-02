import { useCallback, useEffect, useState } from "react";
import { apiGet } from "../services/api-client";

type Status = "checking" | "ok" | "down";

const label: Record<Status, string> = { checking: "Checking", ok: "Connected", down: "Unavailable" };

const probe = (path: string): Promise<Status> =>
  apiGet(path).then(
    () => "ok" as const,
    () => "down" as const,
  );

export default function StatusPage() {
  const [api, setApi] = useState<Status>("checking");
  const [db, setDb] = useState<Status>("checking");

  const check = useCallback(async () => {
    setApi("checking");
    setDb("checking");
    await Promise.all([probe("/health").then(setApi), probe("/ready").then(setDb)]);
  }, []);

  useEffect(() => {
    void check();
  }, [check]);

  return (
    <>
      <h1>NEXUS</h1>
      <p>Connection status for your development environment.</p>
      <dl aria-live="polite">
        <div>
          <dt>API</dt>
          <dd className={api}>{label[api]}</dd>
        </div>
        <div>
          <dt>Database</dt>
          <dd className={db}>{label[db]}</dd>
        </div>
      </dl>
      <button className="secondary" onClick={() => void check()} disabled={api === "checking" || db === "checking"}>
        Check again
      </button>
    </>
  );
}
