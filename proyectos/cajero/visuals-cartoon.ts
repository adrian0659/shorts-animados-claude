// "cajero": every scene draws the same continuous frame of the camera rail (world-cartoon.ts); only the titles change.
CT.shots(['hook', 'smart', 'bank', 'approved', 'cassettes', 'pick', 'sensors', 'count', 'error', 'reject', 'next', 'system'].map((id) => ({ id })),
  cjInit, (t) => cjFrame(t));
