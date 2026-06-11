# strategy_brain/option_structure_factory.py

class OptionStructureFactory:

    def iron_condor(self, context):
        return {
            "name": "IRON_CONDOR",
            "logic": "SELL_OTM_BOTH_SIDES",
            "risk": "DEFINED"
        }

    def directional_call_put(self, context):
        bias = context.get("trend_bias")
        return {
            "name": "CALL_BUY" if bias == "BULLISH" else "PUT_BUY",
            "logic": "DIRECTIONAL",
            "risk": "LIMITED"
        }
