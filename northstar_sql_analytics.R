# NorthStar SQL inside R analytics
# In Google Colab, open this notebook with R runtime or use: https://colab.to/r

install.packages(c('sqldf','dplyr','ggplot2'), repos='https://cloud.r-project.org')
library(sqldf)
library(dplyr)
library(ggplot2)

orders <- read.csv('northstar_dataset/orders.csv')
deliveries <- read.csv('northstar_dataset/deliveries.csv')
complaints <- read.csv('northstar_dataset/complaints.csv')
hubs <- read.csv('northstar_dataset/hubs.csv')

# SQL query 1: delivery status distribution
status_sql <- sqldf("SELECT delivery_status, COUNT(*) AS deliveries FROM deliveries GROUP BY delivery_status ORDER BY deliveries DESC")
print(status_sql)
ggplot(status_sql, aes(x=delivery_status, y=deliveries)) + geom_col() + labs(title='Delivery status distribution')

# SQL query 2: late/failure proxy by hub and zone
hub_sql <- sqldf("SELECT h.zone, COUNT(d.delivery_id) AS deliveries, SUM(CASE WHEN d.delivery_status='Failed' THEN 1 ELSE 0 END) AS failed_deliveries, AVG(d.manual_route_override_count) AS avg_route_overrides, AVG(d.customer_rating_post_delivery) AS avg_rating, AVG(d.fuel_or_charge_cost) AS avg_cost FROM deliveries d LEFT JOIN hubs h ON d.hub_id = h.hub_id GROUP BY h.zone ORDER BY failed_deliveries DESC")
print(hub_sql)
ggplot(hub_sql, aes(x=reorder(zone, failed_deliveries), y=failed_deliveries)) + geom_col() + coord_flip() + labs(title='Failed deliveries by hub zone', x='Zone', y='Failed deliveries')

# SQL query 3: service type order value and delivery status
service_sql <- sqldf("SELECT o.service_type, d.delivery_status, COUNT(*) AS deliveries, AVG(o.order_value) AS avg_order_value, AVG(d.fuel_or_charge_cost) AS avg_cost FROM orders o INNER JOIN deliveries d ON o.order_id=d.order_id GROUP BY o.service_type, d.delivery_status ORDER BY o.service_type, deliveries DESC")
print(service_sql)

# SQL query 4: complaints linked to service type
complaint_sql <- sqldf("SELECT o.service_type, c.complaint_type, COUNT(*) AS complaints, AVG(c.resolution_days) AS avg_resolution_days, AVG(c.compensation_amount) AS avg_compensation FROM complaints c LEFT JOIN orders o ON c.order_id=o.order_id GROUP BY o.service_type, c.complaint_type ORDER BY complaints DESC")
print(complaint_sql)

# SQL query 5: customer-level repeat complaints
repeat_sql <- sqldf("SELECT customer_id, COUNT(*) AS complaint_count, AVG(resolution_days) AS avg_resolution_days, SUM(compensation_amount) AS total_compensation FROM complaints GROUP BY customer_id HAVING COUNT(*) > 1 ORDER BY complaint_count DESC, total_compensation DESC")
print(head(repeat_sql, 20))
