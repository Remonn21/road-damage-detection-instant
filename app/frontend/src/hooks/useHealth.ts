import { useEffect, useState } from "react";
import { getHealth } from "../api";
import type { Health } from "../types";

export function useHealth() {
  const [health, setHealth] = useState<Health | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    getHealth()
      .then(setHealth)
      .catch(() =>
        setError(
          "The model is not available. Check that the server is running, then reload this page.",
        ),
      );
  }, []);

  return { health, error };
}
