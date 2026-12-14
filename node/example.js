const { TarantulaSMM } = require('./tarantulasmm');

const api = new TarantulaSMM(process.env.TARANTULASMM_API_KEY);

(async () => {
  console.log(await api.balance());

  const services = await api.services();
  console.log(`${services.length} services`);
  for (const s of services.slice(0, 5)) {
    console.log(s.service, s.name, s.rate, 'per 1000');
  }

  // Place an order (uncomment and set a real service ID and link):
  // const order = await api.addOrder(1, 'https://www.instagram.com/example', 100);
  // console.log(await api.status(order.order));
})();
