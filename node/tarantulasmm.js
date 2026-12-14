// Minimal Node.js client for the TarantulaSMM API (v2).
// No dependencies; needs Node.js 18+ (built-in fetch). Docs: https://tarantulasmm.com/api

const API_URL = 'https://tarantulasmm.com/api/v2';

class TarantulaSMMError extends Error {}

class TarantulaSMM {
  constructor(apiKey, { apiUrl = API_URL, timeoutMs = 30000 } = {}) {
    if (!apiKey) throw new Error('apiKey is required');
    this.apiKey = apiKey;
    this.apiUrl = apiUrl;
    this.timeoutMs = timeoutMs;
  }

  async request(action, params = {}) {
    const body = new URLSearchParams({ key: this.apiKey, action });
    for (const [name, value] of Object.entries(params)) {
      if (value === undefined || value === null) continue;
      body.append(name, Array.isArray(value) ? value.join(',') : String(value));
    }
    const res = await fetch(this.apiUrl, {
      method: 'POST',
      body,
      headers: { 'User-Agent': 'tarantulasmm-api-node/1.0' },
      signal: AbortSignal.timeout(this.timeoutMs),
    });
    const raw = await res.text();
    let result;
    try {
      result = JSON.parse(raw);
    } catch {
      throw new TarantulaSMMError('Invalid JSON response: ' + raw.slice(0, 200));
    }
    if (result && !Array.isArray(result) && result.error && Object.keys(result).length === 1) {
      throw new TarantulaSMMError(result.error);
    }
    return result;
  }

  services() { return this.request('services'); }
  // Extra fields (comments, usernames, runs, interval, ...) go in `extra`.
  addOrder(service, link, quantity, extra = {}) {
    return this.request('add', { service, link, quantity, ...extra });
  }
  status(orderId) { return this.request('status', { order: orderId }); }
  multiStatus(orderIds) { return this.request('status', { orders: orderIds }); }
  refill(orderId) { return this.request('refill', { order: orderId }); }
  multiRefill(orderIds) { return this.request('refill', { orders: orderIds }); }
  refillStatus(refillId) { return this.request('refill_status', { refill: refillId }); }
  multiRefillStatus(refillIds) { return this.request('refill_status', { refills: refillIds }); }
  cancel(orderIds) { return this.request('cancel', { orders: orderIds }); }
  balance() { return this.request('balance'); }
}

module.exports = { TarantulaSMM, TarantulaSMMError };
