import graphene
import account.schema  # فایل شیما اپلیکیشن اکانت
import cart.schema
import myshop.schema
import orders.schema


# ==========================================
# 1. ROOT QUERY
# ==========================================
class Query(account.schema.Query, cart.schema.Query, myshop.schema.Query, orders.schema.Query, graphene.ObjectType):
    pass


# ==========================================
# 2. ROOT MUTATION
# ==========================================
class Mutation(account.schema.Mutation, cart.schema.Mutation, myshop.schema.Mutation, orders.schema.Mutation,
               graphene.ObjectType):
    pass


schema = graphene.Schema(query=Query, mutation=Mutation)
