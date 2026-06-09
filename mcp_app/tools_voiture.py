from models.voiture import Voiture
from models.user import User
from services.voiture_service import (
get_voitures as service_get_voitures,
)

from services.user_service import (get_users as service_get_users)
def register_tools(mcp):
    # =========================================================
    # READ ALL
    # =========================================================
    @mcp.tool()
    async def get_voitures():
        result = await service_get_voitures()
        return [v.model_dump() for v in result]
    # =========================================================
    # TOOL : VOITURE SELON BUDGET
    # =========================================================
    @mcp.tool()
    async def get_voiture_by_budget(budget: float):
        """
        Retourne la meilleure voiture selon un budget donné
        """
        # 1. récupérer toutes les voitures
        voitures = await Voiture.find().to_list()
        # 2. filtrer celles dans le budget
        candidates = [
            v for v in voitures
            if v.prix <= budget
        ]
        if not candidates:
            return {
                "message": "Aucune voiture disponible dans ce budget",
                "budget": budget
            }
        # 3. scoring intelligent
        def score(voiture):
            # plus récent = meilleur
            score_year = voiture.annee * 10
            # plus proche du budget = meilleur
            score_price = (budget - voiture.prix)
            return score_year - score_price
        # 4. trier par score
        best = max(candidates, key=score)
        # 5. retourner résultat structuré
        return {
            "budget": budget,
            "voiture": {
                "id": str(best.id),
                "marque": best.marque,
                "modele": best.modele,
                "annee": best.annee,
                "prix": best.prix,
                "kilometrage": best.kilometrage,
                "type_carburant": best.type_carburant,
            }
        }
        
        