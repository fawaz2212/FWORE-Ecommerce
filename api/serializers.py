from rest_framework import serializers
from store.models import Product, Category
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from store.models import Review


class ProductSerializer(serializers.ModelSerializer):

    category_name = serializers.StringRelatedField(
        source='category',
        read_only=True
    )

    average_rating = serializers.SerializerMethodField()
    total_reviews = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            'id',
            'name',
            'description',
            'price',
            'category',
            'category_name',
            'image',
            'available',
            'created_at',
            'average_rating',
            'total_reviews',
        ]

        read_only_fields = fields

    def get_average_rating(self, obj):
        result = obj.reviews.aggregate(
            average=__import__('django.db.models', fromlist=['Avg']).Avg('rating')
        )
        return round(result['average'], 1) if result['average'] else 0

    def get_total_reviews(self, obj):
        return obj.reviews.count()


class CategorySerializer(serializers.ModelSerializer):

    class Meta:
        model = Category
        fields = [
            'id',
            'name',
            'slug',
        ]

        read_only_fields = fields

class RegisterSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        validators=[validate_password]
    )

    class Meta:
        model = User
        fields = [
            'id',
            'username',
            'email',
            'password',
        ]

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError(
                "This email is already registered."
            )
        return value

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class ReviewSerializer(serializers.ModelSerializer):

    username = serializers.ReadOnlyField(source='user.username')
    product_name = serializers.ReadOnlyField(source='product.name')

    class Meta:
        model = Review
        fields = [
            'id',
            'username',
            'product',
            'product_name',
            'order',
            'rating',
            'comment',
            'created_at',
            'updated_at'
        ]

        read_only_fields = [
            'id',
            'username',
            'product_name',
            'created_at',
            'updated_at'
        ]