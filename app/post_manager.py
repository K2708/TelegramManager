from app.account_manager import manager
import asyncio


async def send_post_multiple(
    session_names,
    group,
    message
):

    results = []


    for session_name in session_names:

        if session_name not in manager.clients:

            results.append({
                "account": session_name,
                "status": "Failed",
                "message": "Account not connected"
            })

            continue


        try:

            client = manager.clients[session_name]


            await client.send_message(
                group,
                message
            )


            results.append({
                "account": session_name,
                "status": "Success",
                "message": "Post sent"
            })


            # تأخير بسيط بين الحسابات
            await asyncio.sleep(2)


        except Exception as e:

            results.append({
                "account": session_name,
                "status": "Failed",
                "message": str(e)
            })


    return results