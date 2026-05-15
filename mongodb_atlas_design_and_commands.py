# NorthStar MongoDB Atlas Design and PyMongo Implementation
# Replace the connection string with your MongoDB Atlas URI.

# pip install pymongo dnspython pandas

import pandas as pd
from pymongo import MongoClient, ASCENDING, DESCENDING
from datetime import datetime

MONGO_URI = "mongodb+srv://<username>:<password>@<cluster-url>/"
client = MongoClient(MONGO_URI)
db = client["northstar_urban_mobility"]

DATA_DIR = "northstar_dataset"
customers = pd.read_csv(f"{DATA_DIR}/customers.csv")
orders = pd.read_csv(f"{DATA_DIR}/orders.csv")
deliveries = pd.read_csv(f"{DATA_DIR}/deliveries.csv")
complaints = pd.read_csv(f"{DATA_DIR}/complaints.csv")
incidents = pd.read_csv(f"{DATA_DIR}/incidents.csv")
app_events = pd.read_csv(f"{DATA_DIR}/app_events.csv")
vehicles = pd.read_csv(f"{DATA_DIR}/vehicles.csv")
drivers = pd.read_csv(f"{DATA_DIR}/drivers.csv")
hubs = pd.read_csv(f"{DATA_DIR}/hubs.csv")

# Clear collections only when testing
for c in ["customers", "service_cases", "vehicle_events", "app_events", "reference_hubs", "reference_drivers", "reference_vehicles"]:
    db[c].delete_many({})

# Reference collections
if len(hubs): db.reference_hubs.insert_many(hubs.to_dict('records'))
if len(drivers): db.reference_drivers.insert_many(drivers.to_dict('records'))
if len(vehicles): db.reference_vehicles.insert_many(vehicles.to_dict('records'))

# Customer documents with embedded complaints and app interactions
customer_docs = []
for _, cust in customers.iterrows():
    cid = cust['customer_id']
    customer_docs.append({
        "customer_id": cid,
        "profile": cust.to_dict(),
        "orders": orders[orders.customer_id == cid].to_dict('records'),
        "complaints": complaints[complaints.customer_id == cid].to_dict('records'),
        "app_events": app_events[app_events.customer_id == cid].head(50).to_dict('records')
    })
if customer_docs: db.customers.insert_many(customer_docs)

# Service-case documents combining order, delivery, complaint and incident history
case_docs = []
for _, order in orders.iterrows():
    oid = order['order_id']
    order_deliveries = deliveries[deliveries.order_id == oid]
    delivery_docs = []
    for _, d in order_deliveries.iterrows():
        did = d['delivery_id']
        delivery_docs.append({**d.to_dict(), "incidents": incidents[incidents.delivery_id == did].to_dict('records')})
    case_docs.append({
        "order_id": oid,
        "customer_id": order['customer_id'],
        "service_type": order['service_type'],
        "order": order.to_dict(),
        "deliveries": delivery_docs,
        "complaints": complaints[complaints.order_id == oid].to_dict('records'),
        "app_events": app_events[app_events.order_id == oid].to_dict('records')
    })
if case_docs: db.service_cases.insert_many(case_docs)

# Indexing and optimisation
# These indexes support common operational questions: customer case history, service-type analysis, complaints and delivery failures.
db.customers.create_index([("customer_id", ASCENDING)], unique=True)
db.customers.create_index([("profile.home_zone", ASCENDING)])
db.customers.create_index([("complaints.complaint_type", ASCENDING)])
db.service_cases.create_index([("order_id", ASCENDING)], unique=True)
db.service_cases.create_index([("customer_id", ASCENDING)])
db.service_cases.create_index([("service_type", ASCENDING), ("order.priority_level", ASCENDING)])
db.service_cases.create_index([("deliveries.delivery_status", ASCENDING)])
db.service_cases.create_index([("deliveries.hub_id", ASCENDING)])
db.service_cases.create_index([("complaints.severity", ASCENDING), ("complaints.status", ASCENDING)])

# CRUD examples
example_case = db.service_cases.find_one({"complaints": {"$ne": []}}, {"_id":0, "order_id":1, "customer_id":1, "complaints":1})
print(example_case)

db.service_cases.update_one({"order_id":"O00001"}, {"$set":{"analytics_reviewed": True}})

# Aggregation example: failed deliveries by service type
pipeline = [
    {"$unwind":"$deliveries"},
    {"$match":{"deliveries.delivery_status":"Failed"}},
    {"$group":{"_id":"$service_type", "failed_deliveries":{"$sum":1}}},
    {"$sort":{"failed_deliveries":-1}}
]
print(list(db.service_cases.aggregate(pipeline)))

# Query plan / optimisation evidence
query = {"service_type":"Parcel", "deliveries.delivery_status":"Failed"}
print(db.service_cases.find(query).explain()["queryPlanner"])
