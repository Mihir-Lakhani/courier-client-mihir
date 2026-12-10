"""
m04
1. create a Tracking dataclass : awb, status, last_event
2. create a track function as track(awb: str)
3. tracking = self.session.get(url, headers, timeout)
4. tracking is the Response object -> status = 200 | 404
5. if 200 return the Tracking object; only 404 raises ShipmentNotFound; handle other statuses separately
6. When finding the last event by traversing the list with the most recent time and send it in the event key

m05
1. define an update_address(awb, address) method that returns a boolean
2. send a PUT request to /shipments/{awb}/address with the pincode in the JSON payload
3. if 200, return True; if 404, raise ShipmentNotFound with the AWB
4. define a cancel(awb) method that returns a boolean
5. send a DELETE request to /shipments/{awb}
6. if 204, return True without calling .json() because the response body is empty
7. if 409, raise CancellationNotAllowed; if 404, raise ShipmentNotFound with the AWB
8. use the existing session and timeout for both requests, and handle timeout and connection errors
9. for other responses, call raise_for_status() and reject unexpected success codes
"""
