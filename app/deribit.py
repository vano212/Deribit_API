import aiohttp


class DeribitClient:
    def __init__(self):
        # Базовый URL
        self.base_url = "https://www.deribit.com/api/v2/public/get_index_price"

    #Получение цены
    async def get_index_price(self, currency_ticker: str) -> dict:

        request_params = {'index_name': currency_ticker}

        async with aiohttp.ClientSession() as session:
            async with session.get(self.base_url, params=request_params) as response:

                response.raise_for_status()

                response_data = await response.json()

                result_block = response_data.get('result', {})
                current_price = result_block.get('index_price')

                microseconds = response_data.get('usOut', 0)
                unix_seconds = int(microseconds / 1_000_000)

                final_data = {
                    "ticker": currency_ticker,
                    "price": current_price,
                    "timestamp": unix_seconds
                }

                return final_data