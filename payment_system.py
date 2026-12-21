payments = {}

def create_payment(payment_id, customer_id, amount):
  if payment_id not in payments:
    if amount > 0:
      payments[payment_id] = {'customer_id': customer_id, 'amount': amount, 'refunded': 0, 'status': 'PENDING'}
      return True
    else:
      print('Please enter a valid payment amount and try again.')
      return False
  else:
    print('This Payment ID already exists. A duplicate will not be created. Payment Request Rejected')
    return False

def capture_payment(payment_id):
  if payment_id in payments.keys():
    if payments[payment_id]['status'] == 'PENDING':
      payments[payment_id]['status'] = 'SUCCEEDED'
      return True
    else:
      print('This Payment Has Already Succeeded')
      return False
  else:
    print('This Payment Does Not Exist.')
    return False

def refund_payment(payment_id, refund_amount):
  if payment_id not in payments or payments[payment_id]['status'] == 'PENDING':
    print('This Payment Has Not Succeeded Yet.')
    return False
  record = payments[payment_id]
  remaining = record['amount'] - record['refunded']
  if refund_amount > 0 and refund_amount < remaining:
    record['refunded'] += refund_amount
    record['status'] = 'PART-REFUND'
    return True
  if refund_amount > 0 and refund_amount == remaining:
    record['refunded'] += refund_amount
    record['status'] = 'REFUNDED'
    return True
  print('Please enter a valid payment amount and try again.')
  return False

def customer_summary(customer_id):
  total_payments = 0
  total_amount_captured = 0
  total_refunded_amount = 0
  num_pending_payments = 0
  num_full_refunded_payments = 0
  for record in payments.values():
    if record['customer_id'] != customer_id:
      continue
    total_payments += 1
    if record['status'] == 'PENDING':
      num_pending_payments += 1
    else:
      total_amount_captured += record['amount']
      total_refunded_amount += record['refunded']
    if record['status'] == 'REFUNDED':
      num_full_refunded_payments += 1
  net_amount_after_refunds = total_amount_captured - total_refunded_amount
  print('Total Payments Created:', total_payments)
  print('Total Amount Captured:', total_amount_captured)
  print('Total Refunded Amount:', total_refunded_amount)
  print('Net Amount After Refunds:', net_amount_after_refunds)
  print('Pending Payments:', num_pending_payments)
  print('Fully Refunded Payments:', num_full_refunded_payments)
  return {
    'total_payments': total_payments,
    'total_amount_captured': total_amount_captured,
    'total_refunded_amount': total_refunded_amount,
    'net_amount_after_refunds': net_amount_after_refunds,
    'num_pending_payments': num_pending_payments,
    'num_full_refunded_payments': num_full_refunded_payments,
  }

def main():
  payment_id = input('What is the Payment ID: ')
  customer_id = input('What is Your (Customer) ID: ')
  amount = int(input('What is the Amount To Be Paid: '))
  refund_amount = int(input('What is the Amount To Be Refunded: '))
  action = input('What Action would You like to Perform (Create, Capture, Refund, Summary): ')
  if action.upper() == 'CREATE':
    create_payment(payment_id, customer_id, amount)
  elif action.upper() == 'CAPTURE':
    capture_payment(payment_id)
  elif action.upper() == 'REFUND':
    refund_payment(payment_id, refund_amount)
  elif action.upper() == 'SUMMARY':
    customer_summary(customer_id)

if __name__ == '__main__':
  main()
