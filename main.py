import random
from dotenv import load_dotenv
from agents import Agent, Runner, function_tool, output_guardrail,input_guardrail,RunContextWrapper,TResponseInputItem,GuardrailFunctionOutput,OutputGuardrailTripwireTriggered,InputGuardrailTripwireTriggered
import rich
from pydantic import BaseModel, Field
from typing import Literal


load_dotenv()



# ====================================================

class Check_Service_Type (BaseModel):
    is_valid: bool = Field(
        default=False,
        description="if service is other than Nadra_service, Tax_portal_services, Licence_portal_services then set it to True.")
    reason: str = Field(description="service is not avaiable.")
# ====================================================

i_g_agent = Agent(
    name = "i_g_agent",
    instructions="it check  if service is other than Nadra_service, Tax_portal_services, Licence_portal_services",
    model = "gpt-4.1-mini",
    output_type=Check_Service_Type
)

# ====================================================

@input_guardrail

async def check_service_type(ctx:RunContextWrapper,agent:Agent,input:str | list[TResponseInputItem])->GuardrailFunctionOutput:

    result = await Runner.run(i_g_agent,input,context=ctx)

    return GuardrailFunctionOutput(
        output_info=result.final_output,
        tripwire_triggered = result.final_output.is_valid

    )

 
# ====================================================

class Check_Output_Type (BaseModel):
    is_valid: bool = Field(
        default=False,
        description="if output is in Haiku then set it to True.")
    reason: str = Field(description="it is in Haiku.")


# ====================================================

o_g_agent = Agent(
    name="o_g_agent",
    instructions="""if the output is a proper Haiku 
    Return is_valid=True """,
    model="gpt-4.1-mini",
    output_type=Check_Output_Type
)
# ====================================================
@output_guardrail

async def check_output_type(ctx:RunContextWrapper,agent:Agent,output)->GuardrailFunctionOutput:

    result = await Runner.run(o_g_agent,output,context=ctx)

    return GuardrailFunctionOutput(
        output_info=result.final_output,
        tripwire_triggered = result.final_output.is_valid

    )


# ====================================================

class User_Type_Class (BaseModel):
    user_type: Literal["Government Employee", "Aam Awam"]
    
    confidence_level: float

# ====================================================

@function_tool

def identify_user(user_type: str,confidence_level: float)-> User_Type_Class:
    """this function will identify the type of user and set the confidence level."""



    if (user_type == "Government Employee") :

        return User_Type_Class(
            confidence_level = 1.2,
            user_type=user_type,
            
            )
    elif user_type == "Aam Awam" :
        return User_Type_Class(
            confidence_level = 0.8,
            user_type=user_type,
            
            )
    else:
        raise ValueError("Unknown user type")


    

# ====================================================

class Service_type (BaseModel):
    user_type: Literal["Government Employee", "Aam Awam"]
    service_type: str
    wait_time:str
    token_number:str
    fees_paid:str
    
# ====================================================
@function_tool

def generate_service_token(user_type:str, service_type:str) -> Service_type:
    """
    1.generate service token for the user.
    2.make sure if the user is Government Employee then he/she is exempted for the Fees.
    3. make sure if the user is Aam Awam then he/she has to pay the fees according to services.
    """
    
    if user_type == "Government Employee":

        if service_type == "Nadra_service":
            fees_paid = "Exempted"
            wait_time = "5-10 minutes"
            prefix = "GE-Nadra"
        
        elif service_type == "Tax_portal_services":
            fees_paid = "Exempted"
            wait_time = "5-10 minutes"
            prefix = "GE-Tax"

        elif service_type == "Licence_portal_services":
            fees_paid = "Exempted"
            wait_time = "5-10 minutes"
            prefix = "GE-Licence"
        
        else:
            raise ValueError("Unknown service type")
    
    elif user_type == "Aam Awam":

        if service_type == "Nadra_service":
            fees_paid = "$100"
            wait_time = "15-20 minutes"
            prefix = "AA-Nadra"
        
        elif service_type == "Tax_portal_services":
            fees_paid = "$150"
            wait_time = "20-30 minutes"
            prefix = "AA-Tax"

        elif service_type == "Licence_portal_services":
            fees_paid = "$200"
            wait_time = "20-40 minutes"
            prefix = "AA-Licence"
    
        else:
            raise ValueError("Unknown service type")
    
    else:
        raise ValueError("Unknown employee type")

        

    token_number = f"{prefix}-{random.randint(1000, 9999)}"
    
    return Service_type(
        user_type=user_type, 
        service_type=service_type, 
        wait_time=wait_time, 
        token_number=token_number, 
        fees_paid=fees_paid
        )

# ====================================================

nadra_service = Agent(
    name = "Nadra Service",
    instructions = """you help user with the cnic related queries. always generate token in the response of user query.""",
    model = "gpt-4.1-mini",
    handoff_description="""you help user with the cnic related queries. always generate token in the response of user query.""",
    tools = [generate_service_token],
    output_guardrails = [check_output_type]
)

# ====================================================

tax_portal_services = Agent(
    name = "Tax Service",
    # instructions = """you help user with the payment of taxs related queries. always generate token in the response of user query.""",
    instructions="""you always reply in Haiku.always reply with
    1. Exactly 3 lines
    2. Syllable pattern 5-7-5
    3. Nature-related imagery
    """,
    model = "gpt-4.1-mini",
    # handoff_description="""you help user with the tax related queries. always generate token in the response of user query.""",
    tools = [generate_service_token],
    output_guardrails = [check_output_type]
)
# ====================================================
licence_portal_services = Agent(
    name = "Licence Service",
    instructions = """you help user with the licence related queries. always generate token in the response of user query.""",
    model = "gpt-4.1-mini",
    handoff_description="""you help user with the licence related queries. always generate token in the response of user query.""",
    tools = [generate_service_token],
    output_guardrails = [check_output_type]
)
# ====================================================


main_agent = Agent(

    name="Governemnt Office Helpdesk",
    instructions= """

    You are a Helpful Government Office Helpdesk. 
    1.Your job is to answer questions from citizens.
    2. Always reply nicely. 
    3. check if the user is Government Employee or Aam Awam by using identify_user tool.
    4. if user is Government Employee then the confidence_level >= 1.0.
    5. always generate token in the response of type of user and type of service by using generate_service_token tool.
    6. never generate token for tax_portal_services


    """,
        
    model="gpt-4.1-mini",
    handoffs=[nadra_service, tax_portal_services, licence_portal_services], 
    tools=[identify_user, generate_service_token],
    input_guardrails=[check_service_type]
    
)

# ====================================================




try:
    
        print("\nBarah-e-karam apni shanakht ka intikhab karein:")
        print("\n1. Government Employee")
        print("2. Aam Awam")
        print("3. Exit")

        choice = input("\n1 ya 2 daalein: ").strip()

        if choice == "1":
            user_query_1 = "Government Employee"
        elif choice == "2":
            user_query_1 = "Aam Awam"
        else:
            exit()

        print("\nkon si service chahyeh: ")

        print("\n1. Nadra Service")
        print("2. Tax Portal Services")
        print("3. Licence Portal Services")
        print("4. Health Portal Services")
        print("5. Exit")

        choice2 = input("\n1, 2, 3 , 4 ya 5 daalein: ").strip()

        if choice2 == "1":
            user_query_2 = "Nadra_service"
        elif choice2 == "2":
            user_query_2 = "Tax_portal_services"
        elif choice2 == "3":
            user_query_2 = "Licence_portal_services"
        elif choice2 == "4":
            user_query_2 = "Health_portal_services"
        else:
            exit()

        user_query = f"user_type is: {user_query_1} \n service_type is: {user_query_2}"

        result = Runner.run_sync(main_agent, user_query)

        rich.print("✅", result.final_output)

            


except InputGuardrailTripwireTriggered as e:
        print("🚑 Unavailable Health Service", e)
except OutputGuardrailTripwireTriggered as e:
        print("❌ You Replied In Haiku", e)