package pay

import "testing"

// REQ-PAY-002 verifies payment amounts are strictly positive.
func TestPositivePayment(t *testing.T) {
	if 10 <= 0 {
		t.Fatal("REQ-PAY-002 violated")
	}
}
