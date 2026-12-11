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

m06
1. move the repeated request and error handling into one helper method, _request
2. give it the HTTP method and URL, plus JSON and extra headers when needed
3. use self.session.request to send the request with self.timeout
4. catch timeout and connection errors and raise our custom courier exceptions
5. check error status codes and raise the matching exception, like ShipmentNotFound for 404
6. for 409, check the server's error code: ALREADY_PICKED_UP means CancellationNotAllowed
7. read the server's error message; if the body is not valid JSON, use a fallback message
8. keep validation details for 422 and the Retry-After waiting time for 429
9. return the Response object for a successful 2xx response
10. let each calling method check its expected success code before reading the result
11. create_shipment expects 201 and returns Shipment; track expects 200 and returns Tracking
12. update_address expects 200 and returns True; cancel expects 204 and returns True without reading JSON

m08
1. create iter_shipments(status=None, page_size=100) to go through shipments one page at a time
2. start from page 1 and send page and page_size as query parameters, not JSON
3. include the status filter only when one is given
4. pass params through _request and retry so listing uses our existing error handling
5. expect status 200, read the page's items and turn each item into a Shipment
6. yield one shipment at a time; the whole function pauses until the caller asks for the next one
7. after finishing a page, use next_page from the response to fetch the following page
8. stop when next_page is None, without collecting every page into one big list
9. a for loop asks for all shipments one by one; next() lets us ask for one manually
10. page_size controls how many shipments we fetch per request, not how many each yield gives back
"""
