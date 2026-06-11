from datetime import datetime


class MarketCalendar:

    def __init__(self):

        self.weekend = [5, 6]  # Saturday Sunday

    def is_weekend(self):

        today = datetime.now().weekday()

        return today in self.weekend

    def market_open(self):

        if self.is_weekend():
            return False

        return True