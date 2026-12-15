/**
 * Analiz yoklaması: `poll` true döndükçe `intervalMs` arayla tekrarlanır. Aynı anda en fazla bir istek sürer; uygulama
 * arka plandayken yeni istek başlamaz, öne gelince hemen sürer.
 *
 * İstek sürerken arka plana gidip dönmek eskiden ikinci bir döngü başlatıyordu (istek sayısı her seferinde artıyordu).
 */
export function startPolling(poll: () => Promise<boolean>, intervalMs: number, foreground = true) {
  let timer: ReturnType<typeof setTimeout> | undefined;
  let running = false;
  let stopped = false;

  function cancel() {
    if (timer !== undefined) clearTimeout(timer);
    timer = undefined;
  }

  async function run() {
    cancel();
    if (running || stopped) return;
    running = true;
    const again = await poll();
    running = false;
    if (!again) stopped = true;
    if (!stopped && foreground) timer = setTimeout(() => void run(), intervalMs);
  }

  void run();
  return {
    setForeground(value: boolean) {
      const returned = value && !foreground;
      foreground = value;
      if (!value) cancel();
      if (returned) void run();
    },
    stop() {
      stopped = true;
      cancel();
    },
  };
}
