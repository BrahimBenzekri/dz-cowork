import { useEffect, useState } from 'react';

import { apiClient } from '../api/client';

export default function ColdStartBanner() {
  const [status, setStatus] = useState('checking'); // checking | waking | ready | offline

  useEffect(() => {
    let mounted = true;
    const slowTimer = setTimeout(() => {
      if (mounted) setStatus('waking');
    }, 2500);

    apiClient
      .get('/health')
      .then(() => {
        if (mounted) setStatus('ready');
      })
      .catch(() => {
        if (mounted) setStatus('offline');
      })
      .finally(() => clearTimeout(slowTimer));

    return () => {
      mounted = false;
      clearTimeout(slowTimer);
    };
  }, []);

  if (status === 'ready' || status === 'checking') {
    return null;
  }

  return (
    <div
      className={`px-4 py-2 text-center text-sm font-medium ${
        status === 'waking' ? 'bg-amber-100 text-amber-900' : 'bg-rose-100 text-rose-900'
      }`}
    >
      {status === 'waking'
        ? 'Réveil du serveur backend en cours (Render gratuit, ~30s)... Merci de patienter.'
        : 'Impossible de joindre le serveur API pour le moment.'}
    </div>
  );
}
