from dataclasses import dataclass

from sqlalchemy.ext.asyncio import AsyncSession
from infrastructure.database.repo.contracts import ContractRepo
from infrastructure.database.repo.counters import CounterRepo
from infrastructure.database.repo.users import UserRepo
from infrastructure.database.repo.holders import HolderRepo
from infrastructure.database.repo.reviewbots import ReviewbotRepo
from infrastructure.database.repo.counters_value import Counter_ValueRepo
from infrastructure.database.repo.daily_value_counters import Daily_value_counterRepo
from infrastructure.database.repo.all_value_counters import All_value_countersRepo
from infrastructure.database.repo.tarif import TarifRepo
from infrastructure.database.repo.payments_info import Info_paymentsRepo
from infrastructure.database.repo.counters_for_payments import Counters_for_paymentRepo
from infrastructure.database.repo.street import StreetRepo
from infrastructure.database.repo.tribunals import TribunalRepo
from infrastructure.database.repo.acts import ActRepo


@dataclass
class RequestsRepo:
    session: AsyncSession

    @property
    def users(self) -> UserRepo:
        return UserRepo(self.session)

    @property
    def contracts(self) -> ContractRepo:
        return ContractRepo(self.session)

    @property
    def holders(self) -> HolderRepo:
        return HolderRepo(self.session)

    @property
    def reviewbots(self) -> ReviewbotRepo:
        return ReviewbotRepo(self.session)

    @property
    def counters(self) -> CounterRepo:
        return CounterRepo(self.session)

    @property
    def counter_value(self) -> Counter_ValueRepo:
        return Counter_ValueRepo(self.session)

    @property
    def all_value_counters(self) -> All_value_countersRepo:
        return All_value_countersRepo(self.session)

    @property
    def daily_value_counters(self) -> Daily_value_counterRepo:
        return Daily_value_counterRepo(self.session)

    @property
    def tarif(self) -> TarifRepo:
        return TarifRepo(self.session)

    @property
    def info_payments(self) -> Info_paymentsRepo:
        return Info_paymentsRepo(self.session)

    @property
    def counters_for_payments(self) -> Counters_for_paymentRepo:
        return Counters_for_paymentRepo(self.session)

    @property
    def street(self) -> StreetRepo:
        return StreetRepo(self.session)

    @property
    def tribunals(self) -> TribunalRepo:
        return TribunalRepo(self.session)

    @property
    def acts(self) -> ActRepo:
        return ActRepo(self.session)
