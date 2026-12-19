import { Route, Routes } from 'react-router-dom';

import ColdStartBanner from './components/ColdStartBanner.jsx';

function HomePlaceholder() {
  return (
    <main className="mx-auto flex min-h-screen max-w-4xl flex-col items-center justify-center px-6 py-16 text-center">
      <span className="rounded-full bg-emerald-100 px-3 py-1 text-xs font-semibold tracking-wide text-emerald-800 uppercase">
        Projet GL 2025/2026
      </span>
      <h1 className="mt-4 text-4xl font-bold tracking-tight text-slate-900 sm:text-5xl">
        DZ-Cowork
      </h1>
      <p className="mt-4 max-w-2xl text-base text-slate-600">
        Plateforme de réservation de salles de travail et boxes de révision universitaires avec
        protection anti-chevauchement, tarification dynamique et calendrier des jours fériés DZ.
      </p>
      <div className="mt-8 grid w-full max-w-xl grid-cols-1 gap-4 text-left sm:grid-cols-3">
        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs">
          <p className="text-xs font-semibold text-slate-500 uppercase">Tarif Réduit</p>
          <p className="mt-1 text-lg font-bold text-slate-900">-30%</p>
          <p className="mt-1 text-xs text-slate-600">08h-11h ou email universitaire</p>
        </div>
        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs">
          <p className="text-xs font-semibold text-slate-500 uppercase">Quota Actif</p>
          <p className="mt-1 text-lg font-bold text-slate-900">2 max</p>
          <p className="mt-1 text-xs text-slate-600">Réservations simultanées par étudiant</p>
        </div>
        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs">
          <p className="text-xs font-semibold text-slate-500 uppercase">Anti-Conflit</p>
          <p className="mt-1 text-lg font-bold text-slate-900">Atomique</p>
          <p className="mt-1 text-xs text-slate-600">Transaction SQL sécurisée</p>
        </div>
      </div>
    </main>
  );
}

export default function App() {
  return (
    <div className="min-h-screen bg-slate-50">
      <ColdStartBanner />
      <Routes>
        <Route path="/" element={<HomePlaceholder />} />
      </Routes>
    </div>
  );
}
