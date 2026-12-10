import http from 'k6/http';
import { check } from 'k6';
import { Counter } from 'k6/metrics';

const successCount = new Counter('booking_201_success');
const conflictCount = new Counter('booking_409_conflict');
const unexpectedCount = new Counter('booking_other_errors');

export const options = {
  scenarios: {
    concurrent_same_slot: {
      executor: 'per-vu-iterations',
      vus: 200,
      iterations: 1,
      maxDuration: '30s',
    },
  },
};

const BASE_URL = __ENV.API_URL;

export default function () {
  if (!BASE_URL) {
    throw new Error('Missing API_URL env var. Run with: k6 run -e API_URL=https://... tests/load_test_double_booking.js');
  }

  const payload = JSON.stringify({
    doctorId: __ENV.DOCTOR_ID || 'DOC01',
    date: __ENV.BOOKING_DATE || '2026-12-25',
    slot: __ENV.BOOKING_SLOT || '09:00',
    patientName: `Simulated Patient ${__VU}`,
    patientPhone: `0900000${String(__VU).padStart(3, '0')}`,
  });

  const res = http.post(`${BASE_URL}/appointments`, payload, {
    headers: { 'Content-Type': 'application/json' },
  });

  if (res.status === 201) {
    successCount.add(1);
  } else if (res.status === 409) {
    conflictCount.add(1);
  } else {
    unexpectedCount.add(1);
  }

  check(res, {
    'status is 201 or 409': (r) => r.status === 201 || r.status === 409,
  });
}
