import graphene
import graphql_jwt
from graphene_django import DjangoObjectType
from django.contrib.auth import get_user_model
from graphql_jwt.decorators import login_required,staff_member_required
User = get_user_model()


# ==========================================
# 1. TYPES
# ==========================================
class UserType(DjangoObjectType):
    class Meta:
        model = User
        fields = ('id', 'phone', 'first_name', 'last_name', 'address', 'is_staff', 'date_joined')


# ==========================================
# 2. QUERIES
# ==========================================
class Query(graphene.ObjectType):
    me = graphene.Field(UserType, description="Retrieve the logged-in user's details")
    all_users = graphene.List(UserType, description="Retrieve a list of all users (Admin only)")

    @login_required
    def resolve_me(root, info):
        user = info.context.user
        if user.is_anonymous:
            raise Exception("Authentication required. You are not logged in.")
        return user

    @staff_member_required
    def resolve_all_users(root, info):
        user = info.context.user
        if not user.is_staff:
            raise Exception("Permission denied. Admin privileges required.")
        return User.objects.all()


# ==========================================
# 3. MUTATIONS
# ==========================================
class RegisterUser(graphene.Mutation):
    class Arguments:
        phone = graphene.String(required=True)
        password = graphene.String(required=True)
        first_name = graphene.String(required=True)
        last_name = graphene.String(required=True)
        address = graphene.String(required=False)

    user = graphene.Field(UserType)
    success = graphene.Boolean()

    def mutate(root, info, phone, password, first_name, last_name, address=""):
        if User.objects.filter(phone=phone).exists():
            raise Exception("A user with this phone number already exists.")

        user = User.objects.create_user(
            phone=phone,
            password=password,
            first_name=first_name,
            last_name=last_name,
            address=address
        )
        return RegisterUser(user=user, success=True)


class UpdateProfile(graphene.Mutation):
    class Arguments:
        first_name = graphene.String()
        last_name = graphene.String()
        address = graphene.String()

    user = graphene.Field(UserType)

    @login_required
    def mutate(root, info, first_name=None, last_name=None, address=None):
        user = info.context.user
        if user.is_anonymous:
            raise Exception("Authentication required. You are not logged in.")

        if first_name:
            user.first_name = first_name
        if last_name:
            user.last_name = last_name
        if address:
            user.address = address

        user.save()
        return UpdateProfile(user=user)
class ChangePassword(graphene.Mutation):
    class Arguments:
        old_password = graphene.String(required=True)
        new_password = graphene.String(required=True)

    success = graphene.Boolean()

    @login_required
    def mutate(root, info, old_password, new_password):
        user = info.context.user

        if not user.check_password(old_password):
            raise Exception("password incorrect")

        user.set_password(new_password)
        user.save()
        return ChangePassword(success=True)

class Mutation(graphene.ObjectType):
    register = RegisterUser.Field()
    update_profile = UpdateProfile.Field()
    change_password = ChangePassword.Field()

    # JWT Auth Mutations
    token_auth = graphql_jwt.ObtainJSONWebToken.Field()
    verify_token = graphql_jwt.Verify.Field()
    refresh_token = graphql_jwt.Refresh.Field()