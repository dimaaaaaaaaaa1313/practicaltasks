"""Консольная игра «Симулятор фермера». Python 3.10+."""
from dataclasses import dataclass

CROPS = {
    'пшеница': {'seed': 5, 'days': 2, 'sale': 18},
    'кукуруза': {'seed': 12, 'days': 3, 'sale': 45},
    'картошка': {'seed': 20, 'days': 4, 'sale': 75},
}
ANIMALS = {
    'курица': {'price': 40, 'grow': 2, 'feed': 3, 'product': 'яйцо', 'sale': 10},
    'овца': {'price': 150, 'grow': 3, 'feed': 8, 'product': 'шерсть', 'sale': 35},
    'корова': {'price': 350, 'grow': 4, 'feed': 15, 'product': 'молоко', 'sale': 65},
}

@dataclass
class Crop:
    kind: str
    planted_day: int
    watered_day: int = 0
    progress: int = 0

    @property
    def mature(self): return self.progress >= CROPS[self.kind]['days']

@dataclass
class Animal:
    kind: str
    bought_day: int
    fed_day: int = 0
    age: int = 0
    ready: bool = False

    @property
    def adult(self): return self.age >= ANIMALS[self.kind]['grow']

class Farm:
    ACTIONS_PER_DAY = 3
    GOAL = 100_000

    def __init__(self):
        self.money = 100
        self.day = 1
        self.actions = 0
        self.fields = 5
        self.stalls = 3
        self.crops = [Crop('пшеница',1),Crop('пшеница',1)]
        self.animals = [Animal('курица',1)]
        self.harvest = {name:0 for name in CROPS}
        self.products = {info['product']:0 for info in ANIMALS.values()}

    def _act(self):
        self.actions += 1
        if self.actions >= self.ACTIONS_PER_DAY:
            print('Наступила ночь. Фермер ложится спать.')
            self.sleep()

    def _pay(self, amount):
        if self.money < amount: raise ValueError(f'Нужно {amount} монет, есть {self.money}')
        self.money -= amount

    def buy_seed(self, kind):
        if kind not in CROPS: raise ValueError('Неизвестная культура')
        if len(self.crops) >= self.fields: raise ValueError('Нет свободных полей')
        self._pay(CROPS[kind]['seed'])
        self.crops.append(Crop(kind,self.day))
        self._act()

    def buy_animal(self, kind):
        if kind not in ANIMALS: raise ValueError('Неизвестное животное')
        if len(self.animals) >= self.stalls: raise ValueError('Нет свободных мест')
        self._pay(ANIMALS[kind]['price'])
        self.animals.append(Animal(kind,self.day))
        self._act()

    def water(self):
        count=0
        for crop in self.crops:
            if not crop.mature and crop.watered_day != self.day:
                crop.watered_day=self.day; count+=1
        if count == 0: raise ValueError('Нет растений, которые сегодня нужно полить')
        self._act()
        return count

    def feed(self):
        hungry=[a for a in self.animals if a.fed_day != self.day]
        if not hungry: raise ValueError('Все животные уже накормлены')
        cost=sum(ANIMALS[a.kind]['feed'] for a in hungry)
        self._pay(cost)
        for animal in hungry: animal.fed_day=self.day
        self._act()
        return len(hungry),cost

    def collect_harvest(self):
        ready=[c for c in self.crops if c.mature]
        if not ready: raise ValueError('Урожай ещё не созрел')
        for crop in ready: self.harvest[crop.kind]+=1
        self.crops=[c for c in self.crops if not c.mature]
        self._act()
        return len(ready)

    def collect_products(self):
        ready=[a for a in self.animals if a.ready]
        if not ready: raise ValueError('Продукты пока не готовы')
        for animal in ready:
            self.products[ANIMALS[animal.kind]['product']]+=1
            animal.ready=False
        self._act()
        return len(ready)

    def sell(self, kind, quantity):
        if not isinstance(quantity,int) or quantity<=0: raise ValueError('Количество должно быть положительным целым')
        if kind in self.harvest:
            stock=self.harvest; price=CROPS[kind]['sale']
        elif kind in self.products:
            stock=self.products; price=next(a['sale'] for a in ANIMALS.values() if a['product']==kind)
        else: raise ValueError('Неизвестный товар')
        if stock[kind]<quantity: raise ValueError('Недостаточно товара на складе')
        stock[kind]-=quantity
        revenue=price*quantity
        self.money+=revenue
        self._act()
        return revenue

    def upgrade(self, kind):
        if kind=='поля':
            cost=80*self.fields
            self._pay(cost); self.fields+=5
        elif kind=='места':
            cost=100*self.stalls
            self._pay(cost); self.stalls+=3
        else: raise ValueError('Выберите «поля» или «места»')
        self._act()
        return cost

    def rest(self):
        self._act()

    def sleep(self):
        if self.actions<self.ACTIONS_PER_DAY:
            raise ValueError('Спать можно после трёх действий')
        # Рост происходит только при уходе в течение дня.
        for crop in self.crops:
            if not crop.mature and crop.watered_day==self.day:
                crop.progress+=1
        for animal in self.animals:
            if animal.fed_day==self.day:
                animal.age+=1
                if animal.adult: animal.ready=True
        self.day+=1
        self.actions=0
        print(f'Наступил день {self.day}.')

    def status(self):
        print(f'\nДень {self.day}; действий {self.actions}/{self.ACTIONS_PER_DAY}; баланс {self.money}/{self.GOAL}')
        print(f'Поля {len(self.crops)}/{self.fields}; животные {len(self.animals)}/{self.stalls}')
        print('Растения:', ', '.join(f'{c.kind} ({c.progress}/{CROPS[c.kind]["days"]})' for c in self.crops) or 'нет')
        print('Животные:', ', '.join(f'{a.kind} ({"взрослое" if a.adult else str(a.age)+"/"+str(ANIMALS[a.kind]["grow"])}; продукт {"готов" if a.ready else "нет"})' for a in self.animals) or 'нет')
        print('Урожай:',self.harvest,'Продукты:',self.products)
        print('Цель: расширить ферму и накопить 100000 монет.')

    @property
    def won(self): return self.money>=self.GOAL and self.fields>5 and self.stalls>3


def choose_kind(options):
    print('Варианты:',', '.join(options))
    return input('Название: ').strip().lower()


def main():
    farm=Farm()
    print('Симулятор фермера. Автор: Абдрахманов Радик Фаилович, ДЭ-15-24.')
    while True:
        farm.status()
        if farm.won:
            print('Победа! Ферма улучшена, накоплено 100000 монет.'); break
        print('\n1 Купить семена  2 Купить животное  3 Полить растения  4 Кормить животных')
        print('5 Собрать урожай  6 Собрать продукты  7 Продать товар  8 Улучшить ферму')
        print('9 Отдохнуть  0 Выход')
        choice=input('Действие: ').strip()
        if choice=='0': print('Игра завершена.'); break
        try:
            if choice=='1': farm.buy_seed(choose_kind(CROPS))
            elif choice=='2': farm.buy_animal(choose_kind(ANIMALS))
            elif choice=='3': print('Полито:',farm.water())
            elif choice=='4': print('Накормлено, стоимость:',farm.feed())
            elif choice=='5': print('Собрано растений:',farm.collect_harvest())
            elif choice=='6': print('Собрано продуктов:',farm.collect_products())
            elif choice=='7':
                kind=choose_kind(list(CROPS)+list(farm.products))
                qty=int(input('Количество: '))
                print('Получено монет:',farm.sell(kind,qty))
            elif choice=='8': print('Стоимость улучшения:',farm.upgrade(choose_kind(['поля','места'])))
            elif choice=='9': farm.rest()
            else: print('Нет такого пункта меню.')
        except ValueError as exc:
            print('Действие не выполнено:',exc)
        except (KeyboardInterrupt,EOFError):
            print('\nИгра завершена.'); break

if __name__=='__main__': main()
