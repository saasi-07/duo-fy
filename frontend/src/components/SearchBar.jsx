import React, { useState, useEffect, useRef } from "react";
import { Search, Plus, Loader2, Music } from "lucide-react";
import { api } from "../services/api";

/**
 * Debounced song search.
 * Source toggle (iTunes / Spotify) appears when Spotify is configured on the
 * server. Users that have connected a Spotify Premium account can play the
 * full tracks via the Web Playback SDK. Non-Premium users see a "preview only"
 * note for Spotify tracks without a preview_url.
 */
export default function SearchBar({ onAdd }) {
  const [q, setQ] = useState("");
  const [source, setSource] = useState("itunes");  // itunes | spotify
  const [spotifyAvailable, setSpotifyAvailable] = useState(false);
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [open, setOpen] = useState(false);
  const debounceRef = useRef();

  // Detect Spotify availability once
  useEffect(() => {
    (async () => {
      try {
        const { data } = await api.get("/spotify/configured");
        setSpotifyAvailable(!!data.configured);
      } catch (_) {}
    })();
  }, []);

  useEffect(() => {
    if (!q.trim()) { setResults([]); return; }
    clearTimeout(debounceRef.current);
    debounceRef.current = setTimeout(async () => {
      setLoading(true);
      try {
        const path = source === "spotify" ? "/music/spotify/search" : "/music/search";
        const { data } = await api.get(path, { params: { q } });
        setResults(data.results || []);
        setOpen(true);
      } catch (_) {
        setResults([]);
      } finally { setLoading(false); }
    }, 320);
    return () => clearTimeout(debounceRef.current);
  }, [q, source]);

  return (
    <div className="relative" data-testid="search-bar">
      <div className="flex items-center gap-2 bg-zinc-900/60 border border-white/10 rounded-2xl px-4 py-3 focus-within:border-rose-500/50 focus-within:ring-1 focus-within:ring-rose-500/40 transition-all">
        <Search className="w-4 h-4 text-zinc-500 shrink-0" />
        <input
          value={q}
          onChange={(e) => setQ(e.target.value)}
          onFocus={() => results.length && setOpen(true)}
          placeholder={source === "spotify" ? "Search on Spotify (Premium for full track)…" : "Search any song, artist, album…"}
          className="flex-1 bg-transparent outline-none text-sm placeholder:text-zinc-500"
          data-testid="search-input"
        />
        {loading && <Loader2 className="w-4 h-4 text-zinc-500 animate-spin" />}

        {spotifyAvailable && (
          <div className="flex items-center gap-0.5 rounded-full bg-white/[0.04] p-0.5 border border-white/[0.06]" role="group" aria-label="Search source">
            <button
              type="button"
              onClick={() => setSource("itunes")}
              className={`text-[10px] uppercase tracking-[0.18em] px-2.5 py-1 rounded-full transition-colors ${source === "itunes" ? "bg-rose-600 text-white" : "text-zinc-400 hover:text-white"}`}
              data-testid="search-source-itunes"
              title="iTunes — 30-sec previews (works for everyone)"
            >
              iTunes
            </button>
            <button
              type="button"
              onClick={() => setSource("spotify")}
              className={`text-[10px] uppercase tracking-[0.18em] px-2.5 py-1 rounded-full transition-colors flex items-center gap-1 ${source === "spotify" ? "bg-emerald-500 text-black" : "text-zinc-400 hover:text-white"}`}
              data-testid="search-source-spotify"
              title="Spotify — full tracks for Premium listeners"
            >
              <Music className="w-3 h-3" /> Spotify
            </button>
          </div>
        )}
      </div>
      {open && results.length > 0 && (
        <div className="absolute z-30 mt-2 left-0 right-0 max-h-[420px] overflow-y-auto rounded-2xl bg-[#0c0c0c]/95 backdrop-blur-2xl border border-white/10 shadow-[0_24px_60px_-12px_rgba(0,0,0,0.7)]" data-testid="search-results">
          {results.map((s) => (
            <button
              key={s.track_id}
              onClick={() => { onAdd?.(s); setOpen(false); setQ(""); }}
              className="w-full flex items-center gap-3 p-3 hover:bg-white/[0.04] transition-colors text-left"
              data-testid={`search-result-${s.track_id}`}
            >
              {s.artwork ? (
                <img src={s.artwork} alt="" className="w-11 h-11 rounded-md object-cover shrink-0" />
              ) : (
                <div className="w-11 h-11 rounded-md bg-gradient-to-br from-rose-700 to-zinc-900 shrink-0" />
              )}
              <div className="flex-1 min-w-0">
                <p className="text-sm truncate">{s.title}</p>
                <p className="text-xs text-zinc-500 truncate">{s.artist}</p>
              </div>
              {s.source === "spotify" && !s.preview_url && (
                <span className="text-[9px] uppercase tracking-[0.2em] text-emerald-400 mr-1">Premium</span>
              )}
              <Plus className="w-4 h-4 text-zinc-500 group-hover:text-rose-400" />
            </button>
          ))}
        </div>
      )}
      {open && (
        <div className="fixed inset-0 z-20" onClick={() => setOpen(false)} />
      )}
    </div>
  );
}
