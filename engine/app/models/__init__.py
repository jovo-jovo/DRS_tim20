# Svi modeli na jednom mjestu: `from app.models import User, Location`.
#
# Brisanje: svi strani ključevi imaju ondelete="CASCADE", pa baza sama briše
# zavisne redove (npr. brisanje korisnika briše njegove lokacije, ulove, komentare).
# Veze (relationship) idu samo od djeteta ka roditelju (npr. Location.author).
# Ako neko doda vezu u suprotnom smjeru (npr. User.locations), mora da stavi
# passive_deletes=True, da SQLAlchemy ne pokušava sam da briše/mijenja djecu.
from app.models.catch import Catch
from app.models.comment import Comment
from app.models.favorite import Favorite
from app.models.follow import Follow
from app.models.location import Location
from app.models.rating import Rating
from app.models.role_request import RoleRequest
from app.models.user import User

__all__ = [
    "Catch",
    "Comment",
    "Favorite",
    "Follow",
    "Location",
    "Rating",
    "RoleRequest",
    "User",
]
