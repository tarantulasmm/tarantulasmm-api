<?php
require __DIR__ . '/TarantulaSMM.php';

$api = new TarantulaSMM(getenv('TARANTULASMM_API_KEY'));

print_r($api->balance());

$services = $api->services();
echo count($services) . " services\n";
foreach (array_slice($services, 0, 5) as $s) {
    echo $s['service'] . ' ' . $s['name'] . ' ' . $s['rate'] . " per 1000\n";
}

// Place an order (uncomment and set a real service ID and link):
// $order = $api->addOrder(1, 'https://www.instagram.com/example', 100);
// print_r($api->status($order['order']));
