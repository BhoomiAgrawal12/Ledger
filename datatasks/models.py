from dataclasses import dataclass


@dataclass
class Book:
    title: str
    author: str
    year: int | None


@dataclass
class Student:
    name: str
    score: float


@dataclass
class User:
    name: str
    email: str
