"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import { TopBar, Hero, Marquee, SectionHeader, Footer, Skeleton } from "@/components/ui";
import { RankingsTable, type RankRow } from "@/components/rankings-table";
import { LivePanel, type LiveItem } from "@/components/live-panel";
import { PerformancePanel } from "@/components/performance-panel";
import { SettingsPanel } from "@/components/settings-panel";
import { AdminPanel, type StatusPayload } from "@/components/admin-panel";
import type { AppSettings, PerformanceStats, Weights } from "@/lib/quant/types";
import type { NotificationRow, Prediction } from "@/db/schema";
import { History } from "lucide-react";

const STATUS_META: Record<string, { label: string; cls: string }> = {
  pending: { label: "ÎN AȘTEPTARE", cls: "text-amber border-amber/40 bg-amber/10" },
  won: { label: "CÂȘTIGAT", cls: "text-acid border-acid/40 bg-acid/10" },
  lost: { label: "PIERDUT", cls: "text-alert border-alert/40 bg-alert/10" },
  void: { label: "ANULAT", cls: "text-mute border-line bg-panel" },
};

function HistoryTable({ rows, loading }: { rows: Prediction[]; loading: boolean }) {
  if (loading && rows.length === 0) return <Skeleton h={260} />;
  if (rows.length === 0)
    return (
      <div className="corners is-dim flex min-h-[140px] items-center justify-center border border-line bg-panel p-8 text-center font-mono text-[10px] tracking-[0.25em] text-mute">
        NICIO PREDICȚIE ÎNREGISTRATĂ ÎNCĂ — SE POPULEAZĂ AUTOMAT LA FIECARE ANALIZĂ
      </div>
    );
  return (
    <div className="overflow-hidden border border-line">
      <div className="hidden grid-cols-[90px_1.5fr_1.2fr_70px_80px_70px_70px_100px_90px] gap-3 border-b border-line bg-panel2 px-4 py-3 font-mono text-[9px] tracking-[0.22em] text-mute lg:grid">
        <span>DATA</span><span>EVENIMENT</span><span>PIAȚĂ</span>
        <span className="text-right">COTĂ</span><span className="text-right">EV</span><span className="text-right">SCOR</span>
        <span className="text-right">CLV</span><span className="text-right">REZULTAT</span><span className="text-right">PROFIT</span>
      </div>
      {rows.map((p) => {
        const st = STATUS_META[p.status] ?? STATUS_META.pending;
        return (
          <div key={p.id} className="grid grid-cols-3 gap-3 border-b border-line bg-panel px-4 py-3 font-mono text-[11px] last:border-b-0 hover:bg-panel2 lg:grid-cols-[90px_1.5fr_1.2fr_70px_80px_70px_70px_100px_90px] lg:items-center">
            <span className="text-mute">{new Date(p.createdAt).toLocaleDateString("ro-RO", { day: "2-digit", month: "2-digit" })}</span>
            <span className="truncate font-sans text-[13px] font-semibold text-fog">{p.homeTeam} vs {p.awayTeam}{p.finalScore && <span className="ml-2 font-mono text-[10px] text-acid">{p.finalScore}</span>}</span>
            <span className="truncate text-fog/90">{p.marketLabel}</span>
            <span className="text-right text-fog">{p.odds.toFixed(2)}</span>
            <span className="text-right text-acid">+{(p.ev * 100).toFixed(0)}%</span>
            <span className="text-right text-fog">{p.aiScore}</span>
            <span className={`text-right ${p.clv !== null && p.clv >= 0 ? "text-acid" : "text-mute"}`}>{p.clv !== null ? `${p.clv >= 0 ? "+" : ""}${(p.clv * 100).toFixed(1)}%` : "—"}</span>
            <span className="text-right"><span className={`inline-flex border px-2 py-0.5 text-[8px] font-bold tracking-[0.12em] ${st.cls}`}>{st.label}</span></span>
            <span className={`text-right font-bold ${p.profit === null ? "text-mute" : p.profit >= 0 ? "text-acid" : "text-alert"}`}>
              {p.profit === null ? "—" : `${p.profit >= 0 ? "+" : ""}${p.profit.toFixed(2)}u`}
            </span>
          </div>
        );
      })}
    </div>
  );
}

export default function Page() {
  const [rankings, setRankings] = useState<RankRow[]>([]);
  const [rankSource, setRankSource] = useState<string | null>(null);
  const [loadingRank, setLoadingRank] = useState(true);
  const [live, setLive] = useState<{ items: LiveItem[]; notifications: NotificationRow[]; checkedAt: string } | null>(null);
  const [loadingLive, setLoadingLive] = useState(false);
  const [perf, setPerf] = useState<{ stats: PerformanceStats; weights: Weights } | null>(null);
  const [loadingPerf, setLoadingPerf] = useState(false);
  const [history, setHistory] = useState<Prediction[]>([]);
  const [loadingHist, setLoadingHist] = useState(true);
  const [settings, setSettings] = useState<AppSettings | null>(null);
  const [status, setStatus] = useState<StatusPayload | null>(null);
  const [loadingStatus, setLoadingStatus] = useState(true);
  const [sound, setSound] = useState(false);

  const fetchRankings = useCallback(async () => {
    setLoadingRank(true);
    try {
      const res = await fetch("/api/rankings", { cache: "no-store" });
      const data = await res.json();
      setRankings(data.rows ?? []);
      setRankSource(data.source ?? null);
    } catch { /* keep old */ } finally { setLoadingRank(false); }
  }, []);

  const fetchLive = useCallback(async () => {
    setLoadingLive(true);
    try {
      const res = await fetch("/api/live", { cache: "no-store" });
      const data = await res.json();
      setLive({ items: data.items ?? [], notifications: data.notifications ?? [], checkedAt: data.checkedAt });
    } catch { /* silent */ } finally { setLoadingLive(false); }
  }, []);

  const fetchPerf = useCallback(async () => {
    setLoadingPerf(true);
    try {
      const res = await fetch("/api/performance", { cache: "no-store" });
      const data = await res.json();
      setPerf({ stats: data.stats, weights: data.weights });
    } catch { /* silent */ } finally { setLoadingPerf(false); }
  }, []);

  const fetchHistory = useCallback(async () => {
    setLoadingHist(true);
    try {
      const res = await fetch("/api/predictions", { cache: "no-store" });
      const data = await res.json();
      setHistory(data.predictions ?? []);
    } catch { /* silent */ } finally { setLoadingHist(false); }
  }, []);

  const fetchSettings = useCallback(async () => {
    try {
      const res = await fetch("/api/settings", { cache: "no-store" });
      const data = await res.json();
      setSettings(data.settings ?? null);
    } catch { /* silent */ }
  }, []);

  const fetchStatus = useCallback(async () => {
    setLoadingStatus(true);
    try {
      const res = await fetch("/api/status", { cache: "no-store" });
      setStatus(await res.json());
    } catch { /* silent */ } finally { setLoadingStatus(false); }
  }, []);

  useEffect(() => {
    fetchSettings();
    fetchRankings();
    fetchLive();
    fetchPerf();
    fetchHistory();
    fetchStatus();
    const liveTimer = setInterval(fetchLive, 15000); // spec: refresh every 15s
    const statusTimer = setInterval(fetchStatus, 60000);
    return () => {
      clearInterval(liveTimer);
      clearInterval(statusTimer);
    };
  }, [fetchSettings, fetchRankings, fetchLive, fetchPerf, fetchHistory, fetchStatus]);

  const evPlus = useMemo(() => rankings.filter((r) => r.verdict.qualified).length, [rankings]);

  const onSettingsSaved = (s: AppSettings) => {
    setSettings(s);
    fetchRankings(); // re-qualify with new thresholds
  };

  return (
    <main className="relative">
      <TopBar source={rankSource} />
      <Hero
        analyzed={rankings.length}
        evPlus={evPlus}
        roi={perf?.stats && perf.stats.won + perf.stats.lost > 0 ? perf.stats.roi : null}
        hitRate={perf?.stats && perf.stats.won + perf.stats.lost > 0 ? perf.stats.hitRate : null}
      />
      <Marquee />

      <section className="mx-auto max-w-[1500px] px-5 py-14 md:px-10 md:py-20">
        <SectionHeader index="01" title="SEMNALE EV+ PRE-MATCH" sub="MOTOR POISSON · 23 PIEȚE · SCOR AI EXPLICABIL · FILTRE ANTI-ZGOMOT" />
        <RankingsTable rows={rankings} loading={loadingRank} />
        <div className="mt-4 flex justify-end">
          <button onClick={fetchRankings} className="inline-flex items-center gap-2 bg-acid px-5 py-2.5 font-mono text-[10px] font-bold tracking-[0.2em] text-black transition-all hover:shadow-[0_0_22px_rgba(198,255,46,.4)]">
            RE-RULEAZĂ ANALIZA COMPLETĂ
          </button>
        </div>
      </section>

      <section className="border-t border-line bg-panel/40">
        <div className="mx-auto max-w-[1500px] px-5 py-14 md:px-10 md:py-20">
          <SectionHeader index="02" title="MONITOR LIVE" sub="MOMENTUM · PRESIUNE · PROBABILITĂȚI PE FEREASTRĂ 5/10/15 MIN · REFRESH 15S" />
          <LivePanel
            items={live?.items ?? []}
            notifications={live?.notifications ?? []}
            checkedAt={live?.checkedAt ?? null}
            sound={sound}
            onToggleSound={() => setSound((s) => !s)}
            loading={loadingLive}
            onRefresh={fetchLive}
          />
        </div>
      </section>

      <section className="border-t border-line">
        <div className="mx-auto max-w-[1500px] px-5 py-14 md:px-10 md:py-20">
          <SectionHeader index="03" title="PERFORMANȚĂ ȘI BACKTESTING" sub="ROI · HIT RATE · YIELD · CLV · PONDERI AUTO-OPTIMIZATE" />
          <PerformancePanel
            stats={perf?.stats ?? null}
            weights={perf?.weights ?? null}
            loading={loadingPerf}
            onRefresh={() => { fetchPerf(); fetchHistory(); } }
          />
        </div>
      </section>

      <section className="border-t border-line bg-panel/40">
        <div className="mx-auto max-w-[1500px] px-5 py-14 md:px-10 md:py-20">
          <div className="mb-8 flex items-end justify-between gap-6 border-b border-line pb-5">
            <div className="flex items-start gap-4">
              <span className="mt-1 h-6 w-1.5 bg-acid" />
              <div>
                <h2 className="flex items-center gap-3 text-2xl font-bold tracking-tight md:text-4xl">ISTORIC PREDICȚII <History size={22} className="text-acid" /></h2>
                <p className="mt-1 font-mono text-[10px] tracking-[0.28em] text-mute">AUDIT COMPLET · FIECARE PREDICȚIE SETLATĂ ALIMENTEAZĂ MOTORUL ML</p>
              </div>
            </div>
            <span className="text-stroke-acid hidden font-mono text-6xl font-bold leading-none md:block">04</span>
          </div>
          <HistoryTable rows={history} loading={loadingHist} />
        </div>
      </section>

      <section className="border-t border-line">
        <div className="mx-auto max-w-[1500px] px-5 py-14 md:px-10 md:py-20">
          <SectionHeader index="05" title="SETĂRI UTILIZATOR" sub="PRAGURI EV · PIEȚE PREFERATE · LIGI · NOTIFICĂRI · KELLY" />
          <SettingsPanel settings={settings} onSaved={onSettingsSaved} />
        </div>
      </section>

      <section className="border-t border-line bg-panel/40">
        <div className="mx-auto max-w-[1500px] px-5 py-14 md:px-10 md:py-20">
          <SectionHeader index="06" title="ADMIN · STARE SISTEM" sub="API MANAGER · CACHE · BAZĂ DE DATE · LOGURI · DOCUMENTAȚIE" />
          <AdminPanel status={status} loading={loadingStatus} />
        </div>
      </section>

      <Footer />
    </main>
  );
}
