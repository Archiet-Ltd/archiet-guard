# Order-payment requirements

## REQ-PAY-001
When an order payment is submitted, the system shall reject the payment if the amount is zero.

## REQ-PAY-002
When an order payment is submitted, the system shall reject the payment if the amount exceeds the order total.

## REQ-PAY-003
When a refund is requested, the system shall limit the refund to the amount already paid.

## REQ-PAY-004
When a payment is declined by the provider, the system shall record the order as unpaid.

## REQ-PAY-005
When a payment succeeds, the system shall send a receipt to the customer.
