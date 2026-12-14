"""Практическая работа №1: восемь заданий по ООП. Python 3.10+."""
from __future__ import annotations
from dataclasses import dataclass, asdict
from datetime import date
from decimal import Decimal
from math import acos, degrees, hypot, isclose, sqrt
from pathlib import Path
import json
import secrets
import string


# 1. Банковский счёт
@dataclass
class Account:
    owner: str
    number: str
    annual_rate: Decimal
    opened: date
    balance: Decimal = Decimal('0')

    def __post_init__(self):
        self.annual_rate = Decimal(str(self.annual_rate))
        self.balance = Decimal(str(self.balance))
        if not self.owner.strip() or not self.number.strip():
            raise ValueError('Владелец и номер счёта обязательны')
        if self.annual_rate < 0 or self.balance < 0:
            raise ValueError('Ставка и баланс не могут быть отрицательными')

    def change_owner(self, owner: str):
        if not owner.strip(): raise ValueError('Пустая фамилия')
        self.owner = owner

    def deposit(self, amount):
        amount = Decimal(str(amount))
        if amount <= 0: raise ValueError('Сумма должна быть положительной')
        self.balance += amount

    def withdraw(self, amount):
        amount = Decimal(str(amount))
        if amount <= 0 or amount > self.balance: raise ValueError('Некорректная сумма снятия')
        self.balance -= amount

    def accrue_interest(self):
        """Начислить проценты за один год; годовая ставка задаётся в процентах."""
        interest = (self.balance * self.annual_rate / 100).quantize(Decimal('0.01'))
        self.balance += interest
        return interest

    def to_dollars(self, rubles_per_dollar):
        rate = Decimal(str(rubles_per_dollar))
        if rate <= 0: raise ValueError('Курс должен быть положительным')
        return (self.balance / rate).quantize(Decimal('0.01'))


# 2. Квадратное уравнение
@dataclass
class QuadraticEquation:
    a: float
    b: float
    c: float

    def solve(self):
        if isclose(self.a, 0, abs_tol=1e-12):
            if isclose(self.b, 0, abs_tol=1e-12):
                return 'бесконечно много решений' if isclose(self.c, 0, abs_tol=1e-12) else 'нет решений'
            return (-self.c / self.b,)
        d = self.b ** 2 - 4 * self.a * self.c
        if d < -1e-12: return ()  # действительных корней нет
        if isclose(d, 0, abs_tol=1e-12): return (-self.b / (2 * self.a),)
        return tuple(sorted(((-self.b - sqrt(d)) / (2 * self.a),
                             (-self.b + sqrt(d)) / (2 * self.a))))


# 3. Комплексные числа
@dataclass(frozen=True)
class ComplexNumber:
    real: float
    imag: float

    def __add__(self, other): return ComplexNumber(self.real + other.real, self.imag + other.imag)
    def __sub__(self, other): return ComplexNumber(self.real - other.real, self.imag - other.imag)
    def __mul__(self, other):
        return ComplexNumber(self.real * other.real - self.imag * other.imag,
                             self.real * other.imag + self.imag * other.real)


# 4. Векторы как пары концов в R³
@dataclass(frozen=True)
class Point3D:
    x: float
    y: float
    z: float

@dataclass(frozen=True)
class Vector3D:
    start: Point3D
    end: Point3D

    @property
    def components(self):
        return (self.end.x-self.start.x, self.end.y-self.start.y, self.end.z-self.start.z)

    @classmethod
    def from_components(cls, x, y, z):
        return cls(Point3D(0,0,0), Point3D(x,y,z))

    def __add__(self, other):
        return self.from_components(*(a+b for a,b in zip(self.components,other.components)))

    def __sub__(self, other):
        return self.from_components(*(a-b for a,b in zip(self.components,other.components)))

    def dot(self, other): return sum(a*b for a,b in zip(self.components,other.components))
    def length(self): return sqrt(self.dot(self))
    def angle_degrees(self, other):
        den=self.length()*other.length()
        if den == 0: raise ValueError('Угол с нулевым вектором не определён')
        return degrees(acos(max(-1,min(1,self.dot(other)/den))))


# 5. Пароли
class PasswordManager:
    ALPHABET = string.ascii_letters + string.digits

    @staticmethod
    def is_secure(password: str) -> bool:
        return (len(password) >= 10 and
                any(c in string.ascii_lowercase for c in password) and
                any(c in string.ascii_uppercase for c in password) and
                any(c in string.digits for c in password))

    @classmethod
    def generate(cls, length=12):
        if length < 10: raise ValueError('Минимальная длина — 10')
        chars=[secrets.choice(string.ascii_lowercase),
               secrets.choice(string.ascii_uppercase),secrets.choice(string.digits)]
        chars += [secrets.choice(cls.ALPHABET) for _ in range(length-3)]
        secrets.SystemRandom().shuffle(chars)
        return ''.join(chars)


# 6. Плоские фигуры
@dataclass
class Shape:
    x: float
    y: float
    def move(self, dx, dy): self.x += dx; self.y += dy
    def area(self): raise NotImplementedError

@dataclass
class Circle(Shape):
    radius: float
    def __post_init__(self):
        if self.radius <= 0: raise ValueError('Радиус должен быть положительным')
    def resize(self, radius):
        if radius <= 0: raise ValueError('Радиус должен быть положительным')
        self.radius = radius
    def area(self): return 3.141592653589793 * self.radius**2

@dataclass
class Rectangle(Shape):
    width: float
    height: float
    def __post_init__(self): self.resize(self.width,self.height)
    def resize(self,width,height):
        if width <= 0 or height <= 0: raise ValueError('Размеры должны быть положительными')
        self.width,self.height=width,height
    def area(self): return self.width*self.height

@dataclass
class Square(Shape):
    side: float
    def __post_init__(self): self.resize(self.side)
    def resize(self,side):
        if side <= 0: raise ValueError('Сторона должна быть положительной')
        self.side=side
    def area(self): return self.side**2


# 7. Магазин и группа товаров
@dataclass
class Product:
    name: str
    price: Decimal
    def __post_init__(self):
        self.price=Decimal(str(self.price))
        if not self.name or self.price < 0: raise ValueError('Некорректный товар')

@dataclass
class Food(Product):
    expires: date

@dataclass
class Electronics(Product):
    warranty_months: int

@dataclass
class Clothing(Product):
    size: str

class ProductGroup:
    def __init__(self): self.items=[]
    def add(self, product: Product, quantity=1):
        if not isinstance(product,Product) or not isinstance(quantity,int) or quantity <= 0:
            raise ValueError('Требуются товар и положительное целое количество')
        self.items.append((product,quantity))
    def total(self): return sum((p.price*q for p,q in self.items),Decimal('0'))


# 8. Студенты
@dataclass
class Student:
    id: int
    surname: str
    name: str
    patronymic: str
    birth_date: date
    address: str
    phone: str
    faculty: str
    course: int
    group: str
    average_grade: float

    def __post_init__(self):
        if not 1 <= self.course <= 6 or not 0 <= self.average_grade <= 5:
            raise ValueError('Недопустимый курс или средний балл')

    def scholarship(self):
        """Учебное правило: <4 — 0; [4,4.5) — 2000; [4.5,5] — 3000 руб."""
        return 3000 if self.average_grade >= 4.5 else 2000 if self.average_grade >= 4 else 0

class StudentRegistry:
    def __init__(self, students=None): self.students=list(students or [])
    def by_faculty(self, faculty): return [s for s in self.students if s.faculty==faculty]
    def by_faculty_course(self):
        return {(f,c):[s for s in self.students if s.faculty==f and s.course==c]
                for f,c in sorted({(s.faculty,s.course) for s in self.students})}
    def born_after(self, year): return [s for s in self.students if s.birth_date.year > year]
    def by_group(self, group): return [s for s in self.students if s.group==group]
    def export_json(self, path):
        Path(path).write_text(json.dumps([asdict(s) for s in self.students],ensure_ascii=False,
                                         indent=2,default=lambda v:v.isoformat() if isinstance(v,date) else v),encoding='utf-8')
    @classmethod
    def import_json(cls, path):
        rows=json.loads(Path(path).read_text(encoding='utf-8'))
        return cls([Student(**{**row,'birth_date':date.fromisoformat(row['birth_date'])}) for row in rows])


def demo():
    print('1. Счёт')
    acc=Account('Абдрахманов','40817810000000000001',Decimal('10'),date(2026,1,1),Decimal('1000'))
    acc.deposit(500); acc.withdraw(200); acc.change_owner('Иванов')
    print(acc,'Проценты:',acc.accrue_interest(),'USD при 100 ₽/$:',acc.to_dollars(100))
    print('2. Уравнение:',QuadraticEquation(1,-3,2).solve())
    z1,z2=ComplexNumber(2,3),ComplexNumber(1,-4)
    print('3. Комплексные:',z1+z2,z1-z2,z1*z2)
    v1=Vector3D(Point3D(1,1,1),Point3D(4,5,1)); v2=Vector3D.from_components(0,1,0)
    print('4. Векторы:',v1+v2,v1-v2,'скалярное:',v1.dot(v2),'длина:',v1.length(),'угол:',v1.angle_degrees(v2))
    password=PasswordManager.generate()
    print('5. Пароль:',password,'безопасен:',PasswordManager.is_secure(password))
    shapes=[Circle(0,0,2),Square(1,1,3),Rectangle(0,2,4,5)]
    shapes[0].move(2,1); shapes[1].resize(4)
    print('6. Фигуры:',[(type(s).__name__,s.x,s.y,round(s.area(),2)) for s in shapes])
    group=ProductGroup(); group.add(Food('Хлеб',50,date(2026,12,10)),2)
    group.add(Electronics('Чайник',1200,12)); group.add(Clothing('Куртка',3000,'M'))
    print('7. Стоимость группы:',group.total())
    students=StudentRegistry([
        Student(1,'Абдрахманов','Радик','Фаилович',date(2005,6,1),'Казань','+79990000001','Информатика',3,'ДЭ-15-24',4.7),
        Student(2,'Иванова','Анна','Петровна',date(2006,3,2),'Казань','+79990000002','Информатика',2,'ДЭ-12-25',4.2),
        Student(3,'Петров','Илья','Олегович',date(2004,8,7),'Москва','+79990000003','Экономика',3,'ЭК-11-24',3.8)])
    print('8а. Факультет:',[s.surname for s in students.by_faculty('Информатика')])
    print('8б. Факультет и курс:',{str(k):[s.surname for s in v] for k,v in students.by_faculty_course().items()})
    print('8в. После 2005:',[s.surname for s in students.born_after(2005)])
    print('8г. Группа:',[s.surname for s in students.by_group('ДЭ-15-24')])
    print('Стипендии:',[(s.surname,s.scholarship()) for s in students.students])
    students.export_json('students.json')
    assert len(StudentRegistry.import_json('students.json').students)==3
    print('JSON: экспорт и импорт выполнены')

if __name__=='__main__': demo()
