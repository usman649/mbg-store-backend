from modeltranslation.translator import translator, TranslationOptions

from .models import Category, Product, Store


class StoreTranslationOptions(TranslationOptions):
    fields = ('legal_name', 'working_time')


translator.register(Store, StoreTranslationOptions)


class CategoryTranslationOptions(TranslationOptions):
    fields = ('name',)


translator.register(Category, CategoryTranslationOptions)


class ProductTranslationOptions(TranslationOptions):
    fields = ('name', 'description')


translator.register(Product, ProductTranslationOptions)
