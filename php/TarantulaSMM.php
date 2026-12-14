<?php
/**
 * Minimal PHP client for the TarantulaSMM API (v2).
 * Requires the curl extension. Docs: https://tarantulasmm.com/api
 */

class TarantulaSMMException extends Exception {}

class TarantulaSMM
{
    private $apiKey;
    private $apiUrl;
    private $timeout;

    public function __construct($apiKey, $apiUrl = 'https://tarantulasmm.com/api/v2', $timeout = 30)
    {
        if (!$apiKey) {
            throw new InvalidArgumentException('apiKey is required');
        }
        $this->apiKey = $apiKey;
        $this->apiUrl = $apiUrl;
        $this->timeout = $timeout;
    }

    private function request($action, array $params = [])
    {
        $data = ['key' => $this->apiKey, 'action' => $action];
        foreach ($params as $name => $value) {
            if ($value === null) {
                continue;
            }
            $data[$name] = is_array($value) ? implode(',', $value) : $value;
        }

        $ch = curl_init($this->apiUrl);
        curl_setopt_array($ch, [
            CURLOPT_POST => true,
            CURLOPT_POSTFIELDS => http_build_query($data),
            CURLOPT_RETURNTRANSFER => true,
            CURLOPT_TIMEOUT => $this->timeout,
            CURLOPT_USERAGENT => 'tarantulasmm-api-php/1.0',
        ]);
        $raw = curl_exec($ch);
        if ($raw === false) {
            $err = curl_error($ch);
            curl_close($ch);
            throw new TarantulaSMMException('Request failed: ' . $err);
        }
        curl_close($ch);

        $result = json_decode($raw, true);
        if ($result === null) {
            throw new TarantulaSMMException('Invalid JSON response: ' . substr($raw, 0, 200));
        }
        if (is_array($result) && isset($result['error']) && count($result) === 1) {
            throw new TarantulaSMMException($result['error']);
        }
        return $result;
    }

    public function services() { return $this->request('services'); }

    /** Extra fields (comments, usernames, runs, interval, ...) go in $extra. */
    public function addOrder($service, $link = null, $quantity = null, array $extra = [])
    {
        return $this->request('add', array_merge(
            ['service' => $service, 'link' => $link, 'quantity' => $quantity],
            $extra
        ));
    }

    public function status($orderId) { return $this->request('status', ['order' => $orderId]); }
    public function multiStatus(array $orderIds) { return $this->request('status', ['orders' => $orderIds]); }
    public function refill($orderId) { return $this->request('refill', ['order' => $orderId]); }
    public function multiRefill(array $orderIds) { return $this->request('refill', ['orders' => $orderIds]); }
    public function refillStatus($refillId) { return $this->request('refill_status', ['refill' => $refillId]); }
    public function multiRefillStatus(array $refillIds) { return $this->request('refill_status', ['refills' => $refillIds]); }
    public function cancel(array $orderIds) { return $this->request('cancel', ['orders' => $orderIds]); }
    public function balance() { return $this->request('balance'); }
}
