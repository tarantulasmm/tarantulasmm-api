import os

from tarantulasmm import TarantulaSMM

api = TarantulaSMM(os.environ["TARANTULASMM_API_KEY"])

print(api.balance())  # {'balance': '...', 'currency': 'USD'}

services = api.services()
print(len(services), "services")
for s in services[:5]:
    print(s["service"], s["name"], s["rate"], "per 1000")

# Place an order (uncomment and set a real service ID and link):
# order = api.add_order(service=1, link="https://www.instagram.com/example", quantity=100)
# print(api.status(order["order"]))
