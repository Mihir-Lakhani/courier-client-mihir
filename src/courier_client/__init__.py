"""
1. create a Tracking dataclass : awb, status, last_event
2. create a track function as track(awb: str)
3. tracking = self.session.get(url, headers, timeout)
4. tracking is the Response object -> status = 200 | 404
5. if 200 return the Tracking object; only 404 raises ShipmentNotFound; handle other statuses separately
6. When finding the last event by traversing the list with the most recent time and send it in the event key
"""
