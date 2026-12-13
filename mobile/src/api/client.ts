import createClient from "openapi-fetch";

import { authMiddleware } from "../auth/session";
import { API_URL } from "../config";
import type { paths } from "./schema";
import { fetchWithTimeout } from "./timeout";

/**
 * Backend'in OpenAPI tanımından üretilmiş tiplerle çalışan istemci (web ile aynı kütüphane ve aynı tanım).
 * Tek kaynak `web/src/api/openapi.json`; tipler `npm run gen:api` ile buraya üretilir. Backend değişip tipler yeniden
 * üretildiğinde uyumsuz kod derlenmez (`npm run typecheck`).
 */
export const api = createClient<paths>({ baseUrl: API_URL, fetch: (request) => fetchWithTimeout(request) });
api.use(authMiddleware);

export { fieldErrors, problemMessage, type Problem } from "./problem";

/** openapi-fetch hata fırlatmaz; `unwrap(await api.GET(...))` hata yanıtını Problem olarak fırlatır. */
export function unwrap<T>(result: { data?: T; error?: unknown; response: Response }): T {
  if (result.error !== undefined || result.data === undefined) {
    throw result.error ?? { type: "about:blank", title: "Boş yanıt", status: result.response.status };
  }
  return result.data;
}
