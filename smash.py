import asyncio
import random
import re
import sys
from asyncio import Semaphore
from datetime import datetime
from io import BytesIO
from curl_cffi.requests import AsyncSession
from eth_account import Account
from eth_account.messages import encode_defunct
from loguru import logger
from web3 import AsyncWeb3
from random_username.generate import generate_username
import csv
import os


import uuid
import time
import random
import json
import urllib.parse

Account.enable_unaudited_hdwallet_features()
logger.remove()
logger.add(
    sys.stdout,
    colorize=True,
    format="<g>{time:HH:mm:ss:SSS}</g> | <c>{level}</c> | <level>{message}</level>",
)

EMAIL_DOMAINS  = [
            "wibucrypto.pro", "oishi.sbs", "zerexvnz.cfd", "pocari.space", "vegmail.xyz", 
            "ginyumail.xyz", "mailnao.xyz", "pigpog.xyz", "wenlo.xyz", "genlola.xyz",
            "animoca.xyz", "mavmail.xyz", "nearmail.xyz", "nfpmail.xyz", "acemail.xyz",
            "zengmail.xyz", "nodepayy.xyz", "idnmail.xyz", "jtexmall.xyz", "salsabilfoundation.org",
            "kaneapp.top", "melvinscharity.org", "d3code.my", "energyinstitue.forum", "gptlearning.info",
            "wibudaos.fun", "code2earn.xyz", "tiptip.lol", "pixelstorm.org", "nftmail.digital",
            "reverb.quest", "angelswat.xyz", "blueskytech.forum", "mindink.sbs", "bytenest.cfd",
            "codespark.my", "tuanhoang.xyz", "coolbin.xyz", "ubismxc.homes", "gatm.pics",
            "grimoire.sbs", "ftmo.my", "heliosacademy.forum"
]


class Mail:
    def __init__(self, username, proxy=None):
        self.username = username
        self.http = AsyncSession(timeout=120, proxy=proxy)
        self.codeMail = None

    async def get_code(self):

        for i in range(10):
            try:
                response = await self.http.get(f"https://tmail.wibucrypto.pro/api/messages/{self.username}/ASxzIlNq7Tc5rwMORmGh")
                json_data = response.json()
                mail_content = json_data[0]['content']

                pattern = r'https://auth\.orochi\.network\?token=([\w-]+)'
                
                match = re.search(pattern, str(mail_content))
                if match:
                    self.codeMail = match.group(1)  # The captured token is the first group
                    return True
            except Exception as e:
                logger.error(f"Error fetching email code: {e}")
            await asyncio.sleep(10)
        return False 
    

class Orichi:
    def __init__(
        self,
        ref_code,
    ) -> None:
        self.headers = {
                    "Accept": "*/*",
                    "Accept-Language": "en-US,en;q=0.9",
                    "Content-Type": "application/json",
                    "Referer": "https://smash.goneural.ai/",
                    "User-Agent": (
                        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) "
                        "Chrome/137.0.0.0 Safari/537.36"
                    ),
                    "Sec-Fetch-Dest": "empty",
                    "Sec-Fetch-Mode": "cors",
                    "Sec-Fetch-Site": "same-origin",
                    "sec-ch-ua": "\"Google Chrome\";v=\"137\", \"Chromium\";v=\"137\", \"Not/A)Brand\";v=\"24\"",
                    "sec-ch-ua-mobile": "?0",
                    "sec-ch-ua-platform": "\"Windows\"",
                }

        self.http = AsyncSession(
            timeout=30,
            headers=self.headers,
            impersonate="chrome120",
            proxy=proxy,
        )

        self.web3 = AsyncWeb3(
            AsyncWeb3.AsyncHTTPProvider("https://blast.blockpi.network/v1/rpc/public")
        )
        acct, mnemonic = Account.create_with_mnemonic()
        self.accountweb3 = self.web3.eth.account.from_key(acct.key.hex())
        self.ref_code = ref_code

        # Generate random nonce
        self.nonce = None

        # init twitter client
        self.private_key = acct.key.hex()
        self.token = None
        self.walletConnected = False
        emaildomain_cfg = random.choice(EMAIL_DOMAINS)
        self.username = str(generate_username(1)[0])[:10]
        self.tele =  self.username + str(random.randrange(1,9999))  
        self.email = self.tele.lower() +'@'+ emaildomain_cfg
        self.mail_client = Mail(self.email, proxy)
        self.logincode = None
        self.temp_headers = None
        self.bearer_token = None
        self.ref_code  = ref_code
        self.crsf_token = None
    
    async def send_TOP(self):
        try:
            data = {
                    "operationName": "UserSendOTP",
                    "variables": {
                        "email": self.email,
                        "recaptchaToken": "recaptchaToken"
                    },
                    "query": """
                    mutation UserSendOTP($recaptchaToken: String!, $email: String!) {
                        userSendOTP(recaptchaToken: $recaptchaToken, email: $email)
                    }
                    """
                }

            response = await self.http.post(
                "https://auth-api.orochi.network/graphql", json=data
            )

            if response.status_code == 200:
                response_json = response.json()
                if response_json.get("errors"):
                    logger.error(f"Error sending OTP: {response_json['errors']}")
                    return False
                else:
                    logger.success(f"OTP sent to {self.email}")
                    return True
            else:   
                logger.error(f"Error sending OTP: {response.status_code}")
                return False
        except Exception as e:
            logger.error(f"Error sending OTP: {e}")
            return False
        

    
    async def verify_code(self):
        if not await self.send_TOP():
            return False
        try:
            await self.mail_client.get_code()
            token = self.mail_client.codeMail
            data = {
                        "operationName": "UserSignInWithEmail",
                        "variables": {
                            "email": self.email,
                            "token": token,
                            "redirectUrl": "https://onprover.orochi.network"
                        },
                        "query": """
                        mutation UserSignInWithEmail($email: String!, $token: String!, $redirectUrl: String!) {
                            userSignInWithEmail(email: $email, token: $token, redirectUrl: $redirectUrl)
                        }
                        """
                    }
            response = await self.http.post("https://auth-api.orochi.network/graphql", json=data)
            if response.status_code == 200:
                response_json = response.json()
                if response_json.get("errors"):
                    logger.error(f"Error verifying code: {response_json['errors']}")
                    return False
                else:
                    url = response_json['data']['userSignInWithEmail']
                    match = re.search(r'code=([\w-]+)', url)
                    if match:
                        self.logincode = match.group(1)
                        logger.success(f"Extracted code: {self.logincode}")
                    else:
                        logger.error("Code not found in URL.")
                        return False
                    
                    logger.success(f"Code verified successfully")
                    return True
            else:   
                logger.error(f"Error verifying code: {response.status_code}")
                return False
        except Exception as e:
            logger.error(f"Error verifying code: {e}")
            return False
        

    async def  make_posthog_cookie() -> str:
        start_ts = int(time.time() * 1000)
        last_ts  = start_ts + random.randint(10, 150)  

        cookie_obj = {
            "distinct_id": str(uuid.uuid4()),          
            "$sesid": [
                last_ts,                                
                str(uuid.uuid4()),                     
                start_ts                                
            ],
            "$initial_person_info": {
                "r": "$direct",
                "u": "https://smash.goneural.ai/"
            }
        }

        return urllib.parse.quote(json.dumps(cookie_obj, separators=(",", ":")))
    
    async def get_session(self):
        cookie_value = await self.make_posthog_cookie()
        self.http.cookies.set(
            name   = "posthog_session",
            value  = cookie_value,
            domain = "smash.goneural.ai",
            path   = "/"
        )

        url = "https://smash.goneural.ai/api/auth/session"
        resp = await self.http.get(url, headers=self.headers)

        if resp.status_code != 200:
            logger.error(f"Failed to retrieve session: {resp.status_code}")
            return False

        # ---- 3. Parse the cookies in the response ----
        self.csrf_token = None               # correct spelling
        for c in resp.cookies.jar:           # httpx exposes a CookieJar
            logger.info(f"{c.name} = {c.value}")
            if c.name == "__Host-next-auth.csrf-token":
                # value format: "<secret>%7C<hash>"
                self.csrf_token = c.value.split("%7C", 1)[0]

        if self.csrf_token:
            logger.success("Session & CSRF token acquired.")
            return True

        logger.warning("Session OK but CSRF token not found.")
        return False
        

